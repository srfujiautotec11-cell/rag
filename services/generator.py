from google import genai
from langchain_ollama import ChatOllama
from typing import List, Dict
from config import config
import os

class GeneratorService:
    def __init__(self):
        self.llm_source = config.LLM_SOURCE
        self.client = None
        
        if self.llm_source == "ollama":
            self.model = ChatOllama(
                base_url=os.getenv("OLLAMA_BASE_URL", config.OLLAMA_BASE_URL),
                model=os.getenv("OLLAMA_MODEL", config.OLLAMA_MODEL),
                temperature=0.3
            )
        else:
            api_key = os.getenv("GEMINI_API_KEY")
            self.client = None
            if api_key:
                self.client = genai.Client(api_key=api_key)
            
            self.model_name = os.getenv("GENERATION_MODEL", config.GENERATION_MODEL)
           # print(f"DEBUG: GeneratorService initialized for model: {self.model_name}")
            
            # DEBUG: List available models to debug the 404 error
           # try:
               # print("DEBUG: Listing available models...")
                #for m in self.client.models.list():
                #    print(f" - {m.name}")
           # except Exception as e:
           #     print(f"DEBUG: Failed to list models: {e}")

    def generate_response(self, query: str, context_chunks: List[Dict]) -> str:
        if not self.client and self.llm_source != "ollama":
            api_key = os.getenv("GEMINI_API_KEY")
            if api_key:
                self.client = genai.Client(api_key=api_key)
            else:
                raise ValueError("Gemini API Key not found. Please configure it in the Launcher.")

        context_text = "\n\n".join([
            f"[Source: {chunk['filename']}]\n{chunk['text']}"
            for chunk in context_chunks
        ])
        
        prompt = f"""You are a helpful assistant that answers questions based on the provided context from the user's personal knowledge base.

Context from documents:
{context_text}

User Question: {query}

Instructions:
- Answer the question using ONLY the information provided in the context above.
- If the context doesn't contain enough information to answer the question, say so clearly.
- Cite which sources you used (mention the filename) when providing information.
- Be concise but complete in your answer.

Answer:"""
        
        if self.llm_source == "ollama":
            response = self.model.invoke(prompt)
            return response.content
        else:
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
                return response.text
            except Exception as e:
                print(f"Error during content generation: {e}")
                return f"An error occurred while communicating with the Gemini API: {e}"

generator_service = GeneratorService()
