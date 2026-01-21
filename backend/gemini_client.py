# backend/gemini_client.py

"""
Google Generative AI Client
Handles interaction with Google Gemini API for embeddings and generation
"""

import os
import google.generativeai as genai
from typing import List, Optional
import time

class GeminiClient:
    """Client for Google Generative AI API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize Gemini client with API key."""
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        
        genai.configure(api_key=self.api_key)
        self.model_name_embed = "models/text-embedding-004"
        self.model_name_gen = "gemini-flash-latest"
        # self.model_name_gen = "gemini-2.0-flash"
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding using Google text-embedding-004.
        """
        try:
            response = genai.embed_content(
                model=self.model_name_embed,
                content=text,
            )
            return response['embedding']
        except Exception as e:
            raise ValueError(f"Error generating embedding: {str(e)}")
    
    def generate_response(
        self,
        query: str,
        context: str,
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """
        Generate response using Gemini Flash with augmented context.
        Ensures the model stays grounded in the policy document.
        """
        try:
            # Construct the full prompt with context
            full_prompt = f"""{system_prompt}

Policy Context:
{context}

User Question:
{query}

Please provide a helpful answer based ONLY on the policy context provided above."""
            
            model = genai.GenerativeModel(self.model_name_gen)
            response = model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                ),
            )
            
            return response.text
        except Exception as e:
            raise ValueError(f"Error generating response: {str(e)}")


class GeminiRAGClient:
    """Combined RAG client using Gemini for embeddings and generation."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.client = GeminiClient(api_key)
    
    def answer_question(
        self,
        query: str,
        context: str,
        system_prompt: str,
        use_google_embeddings: bool = True
    ) -> str:
        """
        Answer a question using Gemini with retrieved context.
        """
        return self.client.generate_response(
            query=query,
            context=context,
            system_prompt=system_prompt,
            temperature=0.3,  # Lower temperature for factual answers
            max_tokens=800,
        )
    
    def batch_generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batch.
        Note: Gemini API has rate limits, so batch requests with delays.
        """
        embeddings = []
        for text in texts:
            try:
                embedding = self.client.generate_embedding(text)
                embeddings.append(embedding)
                # Add delay to respect rate limits
                time.sleep(0.1)
            except Exception as e:
                print(f"Error generating embedding: {str(e)}")
                embeddings.append([])  # Empty embedding on error
        
        return embeddings
