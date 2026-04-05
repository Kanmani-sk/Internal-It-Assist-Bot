from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.utils.extractor import extract_text_from_pdf, extract_text_from_txt
from backend.utils.chunker import split_into_chunks
from backend.services.vector_store import store_chunks_in_faiss
from backend.utils.logger import get_logger
import logging

logger = get_logger(__name__)
router = APIRouter()

# Temporary in-memory storage for extracted texts
# Realistically this becomes vector DB or SQL in later steps.
temp_text_storage = {}

from backend.routes.auth import get_current_user
from fastapi import Depends

@router.post("/upload-doc")
async def upload_document(
    file: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
        
    ext = file.filename.split('.')[-1].lower()
    if ext not in ['pdf', 'txt']:
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported")
        
    try:
        content = await file.read()
        
        extracted_text = ""
        if ext == 'pdf':
            extracted_text = extract_text_from_pdf(content)
        elif ext == 'txt':
            extracted_text = extract_text_from_txt(content)
            
        if not extracted_text or not extracted_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text or file is empty")
            
        # Store temporarily using filename as key
        temp_text_storage[file.filename] = extracted_text.strip()
        
        # Split into chunks
        chunks = split_into_chunks(extracted_text)
        
        # Store in FAISS
        store_chunks_in_faiss(file.filename, chunks)

        # ── Invalidate query cache so fresh results are returned immediately ──
        try:
            from backend.routes.chat import query_cache
            query_cache.clear()
            logger.info(f"Query cache cleared after indexing '{file.filename}'")
        except Exception as cache_err:
            logger.warning(f"Could not clear query cache: {cache_err}")
        
        return {
            "filename": file.filename, 
            "status": "success", 
            "chunks_created": len(chunks),
            "total_text_length": len(extracted_text),
            "message": "Document uploaded, chunked, and stored in FAISS."
        }
    except Exception as e:
        logger.error(f"Error extracting text from {file.filename}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
