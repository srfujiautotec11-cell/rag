from google import genai
from google.genai import types
from langchain_ollama import OllamaEmbeddings
from typing import List
from config import config
import os
import time

class EmbeddingService:
    def __init__(self):
        self.llm_source = config.LLM_SOURCE
        self.client = None
        
        if self.llm_source == "ollama":
            self.ollama_embeddings = OllamaEmbeddings(
                base_url=os.getenv("OLLAMA_BASE_URL", config.OLLAMA_BASE_URL),
                model="mxbai-embed-large" # standard ollama embedding model
            )
        else:
            self.api_key = os.getenv("GEMINI_API_KEY")
            self.client = None
            if self.api_key:
                self.client = genai.Client(api_key=self.api_key)

    def generate_embeddings_batch(self, chunks: List[str]) -> List[List[float]]:
        if self.llm_source == "ollama":
            return self.ollama_embeddings.embed_documents(chunks)

        if not self.client:
            self.api_key = os.getenv("GEMINI_API_KEY")
            if self.api_key:
                self.client = genai.Client(api_key=self.api_key)
            else:
                raise ValueError("Gemini API Key not found. Please configure it in the Launcher.")

        embeddings = []
        batch_size = 100
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            # Simple retry mechanism for network/rate limit issues
            for attempt in range(3):
                try:
                    # Correctly implementing task_type within the config object
                    response = self.client.models.embed_content(
                        model=config.EMBEDDING_MODEL,
                        contents=batch,
                        config=types.EmbedContentConfig(
                            task_type="RETRIEVAL_DOCUMENT",
                            output_dimensionality=config.EMBEDDING_DIMENSION
                        )
                    )
                    
                    batch_embeddings = [e.values for e in response.embeddings]
                    embeddings.extend(batch_embeddings)
                    break # Success, exit retry loop
                except Exception as e:
                    print(f"Error generating embeddings batch (Attempt {attempt+1}/3): {e}")
                    if attempt == 2: # Last attempt failed
                        raise e
                    time.sleep(2 * (attempt + 1)) # Exponential backoff: 2s, 4s
                
        return embeddings

    def generate_query_embedding(self, query: str) -> List[float]:
        if self.llm_source == "ollama":
            return self.ollama_embeddings.embed_query(query)

        if not self.client:
            self.api_key = os.getenv("GEMINI_API_KEY")
            if self.api_key:
                self.client = genai.Client(api_key=self.api_key)
            else:
                raise ValueError("Gemini API Key not found.")

        # Add retry logic for queries as well to handle cloud network blips
        for attempt in range(3):
            try:
                # Correctly implementing task_type within the config object
                response = self.client.models.embed_content(
                    model=config.EMBEDDING_MODEL,
                    contents=query,
                    config=types.EmbedContentConfig(
                        task_type="RETRIEVAL_QUERY",
                        output_dimensionality=config.EMBEDDING_DIMENSION
                    )
                )
                return response.embeddings[0].values
            except Exception as e:
                print(f"Error generating query embedding (Attempt {attempt+1}/3): {e}")
                if attempt == 2:
                    raise e
                time.sleep(1)

embedding_service = EmbeddingService()
