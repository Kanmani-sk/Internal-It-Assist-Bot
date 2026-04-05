import requests
import json
import logging
import time

from backend.core.config import settings

logger = logging.getLogger(__name__)

OLLAMA_URL = f"{settings.OLLAMA_BASE_URL}/api/generate"

def generate_text(prompt: str, model: str = settings.OLLAMA_MODEL) -> str:
    """
    Sends a prompt to the local Ollama instance and returns the generated text.
    Uses llama3 by default (via settings).
    """
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    
    try:
        logger.info(f"Sending request to Ollama: {OLLAMA_URL} with model: {model}")
        response = requests.post(OLLAMA_URL, json=payload, timeout=90) # slightly shorter timeout
        
        # Check if the request was successful
        response.raise_for_status()
        
        # Parse the JSON response
        result = response.json()
        
        # Extract the generated response text
        generated_text = result.get("response", "").strip()
        
        if not generated_text:
            logger.warning("Ollama returned an empty response.")
            return "No response generated from the LLM. Please try again with more details."
            
        return generated_text
        
    except requests.exceptions.ConnectionError:
        logger.error("Failed to connect to Ollama. Is it running?")
        return "Offline Mode: LLM service is currently unavailable. Please ensure Ollama is running locally."
    except requests.exceptions.Timeout:
        logger.error("Ollama request timed out.")
        return "The request to the LLM timed out. The model may lead to a slower response for complex queries."
    except requests.exceptions.RequestException as e:
        logger.error(f"An error occurred while communicating with Ollama: {str(e)}")
        return "I encountered an error trying to process your request offline. Please contact IT support."
    except Exception as e:
        logger.error(f"Unexpected error in LLM service: {str(e)}")
        return "An internal error occurred while generating the response."

def get_fallback_answer():
    return "The assistant is currently in limited mode. Please contact helpdesk@kanz.com for urgent IT needs."
