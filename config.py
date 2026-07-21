import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class Config:
    # --- Core Credentials & Selection ---
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    
    # --- LLM Selection: "gemini" or "ollama" ---
    LLM_SOURCE: str = os.getenv("LLM_SOURCE", "gemini")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")

    # --- File Paths ---
    # Default save path for processed files from the Ingestion tab.
    # Can be overridden in the .env file.
    FILE_SAVE_PATH: str = os.getenv("FILE_SAVE_PATH", "output")

    # --- Model & RAG Parameters ---
    EMBEDDING_MODEL: str = "models/text-embedding-004"
    # Updated default to the available model version
    GENERATION_MODEL: str = "gemini-2.5-flash"
    
    ALLOWED_FILE_TYPES = ['pdf', 'txt', 'md', 'docx', 'doc']
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 80
    TOP_K_RESULTS: int = 5
    
    EMBEDDING_DIMENSION: int = 1024

config = Config()
