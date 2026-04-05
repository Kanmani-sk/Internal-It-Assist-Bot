from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
import os
from pathlib import Path

# Project root directory for absolute paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "Internal IT Assist Bot"
    
    # ── Ollama Settings ──
    # Default: http://127.0.0.1:11434 (Real). For Mock use http://127.0.0.1:11435
    OLLAMA_BASE_URL: str = Field(default="http://127.0.0.1:11434")
    OLLAMA_MODEL: str = "llama3"
    
    # ── Vector DB Settings ──
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    DATA_DIR: str = os.path.join(str(BASE_DIR), "backend", "data")
    INDEX_FILE: str = os.path.join(DATA_DIR, "faiss.index")
    METADATA_FILE: str = os.path.join(DATA_DIR, "metadata.pkl")
    
    # ── SQLite DB Settings ──
    DATABASE_URL: str = f"sqlite:///{os.path.join(str(BASE_DIR), 'it_assist_bot.db')}"
    
    # ── Auth Settings ──
    # [WARNING] Ensure SECRET_KEY is set via environment variable in production!
    SECRET_KEY: str = Field(default="DEVELOPMENT_ONLY_KEY_CHANGE_ME_NOW_2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440 # 24 hours
    
    # Standard Pydantic configuration for .env loading
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()
