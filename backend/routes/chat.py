from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
import time
import logging
from cachetools import TTLCache
from sqlalchemy.orm import Session

from backend.services.vector_store import search_similar_chunks
from backend.utils.prompt_builder import build_rag_prompt
from backend.services.llm import generate_text, get_fallback_answer
from backend.utils.logger import get_logger
from backend.utils.csv_logger import log_query_to_csv
from backend.routes.auth import get_current_user
from backend.models.dbSetup import get_db, ChatRecord

router = APIRouter()
logger = get_logger(__name__)

# Cache to store previous identical queries
query_cache = TTLCache(maxsize=100, ttl=3600)

class ChatRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5

class ChatResponse(BaseModel):
    id: Optional[int] = None
    query: str
    answer: str
    retrieved_context: list[dict]
    confidence_score: float
    response_time_ms: int

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """
    Main chat endpoint that retrieves context from FAISS and generates a response using Ollama llama3.
    """
    if not request.query.strip():
        logger.warning(f"Empty query received from {current_user}")
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    # Audit log
    logger.info(f"USER_AUDIT: {current_user} asking: {request.query}")
    
    start_time = time.time()
    
    # Check Cache for identical queries to save processing time
    cached_data = query_cache.get(request.query)
    if cached_data:
        logger.info(f"Returning cached response for query: '{request.query}'")
        response_time_ms = int((time.time() - start_time) * 1000)
        
        # Log cached response to DB
        try:
            db_log = ChatRecord(
                username=current_user,
                query=request.query,
                response=cached_data["answer"],
                confidence_score=cached_data["confidence_score"]
            )
            db.add(db_log)
            db.commit()
            db.refresh(db_log)
        except Exception as e:
            logger.error(f"DB logging failed for cached response by {current_user}: {str(e)}")
            
        return ChatResponse(
            id=db_log.id if 'db_log' in locals() else None,
            query=request.query,
            answer=cached_data["answer"],
            retrieved_context=cached_data["retrieved_context"],
            confidence_score=cached_data["confidence_score"],
            response_time_ms=response_time_ms
        )
        
    try:
        # 1. Retrieve relevant context from FAISS
        try:
            similar_chunks = search_similar_chunks(request.query, top_k=request.top_k)
        except Exception as e:
            logger.error(f"Search retrieval failed: {str(e)}")
            similar_chunks = []
        
        # 2. Heuristic Confidence Score (normalized from L2 distance)
        # Distance 0.0 -> 100%, Distance 1.5+ -> 0%
        best_distance = similar_chunks[0].get("distance", 2.0) if similar_chunks else 2.0
        confidence_score = round(max(0, 100 * (1 - (best_distance / 1.5))), 1)

        # 3. Prompt Construction using RAG pattern
        prompt = build_rag_prompt(request.query, similar_chunks)
        
        # 4. Generate response via Ollama (llama3)
        try:
            answer = generate_text(prompt)
        except Exception as e:
            logger.error(f"LLM generation failed: {str(e)}")
            answer = get_fallback_answer()
            
        response_time_ms = int((time.time() - start_time) * 1000)
        
        # 5. Persistent Audit & CSV Logging
        try:
            db_log = ChatRecord(
                username=current_user, 
                query=request.query, 
                response=answer, 
                confidence_score=confidence_score
            )
            db.add(db_log)
            db.commit()
            db.refresh(db_log)
            log_query_to_csv(request.query, response_time_ms, False, answer)
        except Exception as e:
            logger.error(f"Persistence error for {current_user}: {str(e)}")
        
        # 6. Update Cache
        query_cache[request.query] = {
            "answer": answer,
            "retrieved_context": similar_chunks,
            "confidence_score": confidence_score
        }
        
        return ChatResponse(
            id=db_log.id if 'db_log' in locals() else None,
            query=request.query,
            answer=answer,
            retrieved_context=similar_chunks,
            confidence_score=confidence_score,
            response_time_ms=response_time_ms
        )
        
    except Exception as e:
        logger.error(f"Critical error in chat workflow: {str(e)}")
        raise HTTPException(status_code=500, detail="An internal error occurred during the chat process.")
