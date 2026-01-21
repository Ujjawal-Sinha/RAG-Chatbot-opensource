# backend/rag_pipeline.py

"""
RAG Pipeline for Medical Insurance Chatbot
Handles vector storage, retrieval, and context-augmented generation
"""

import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
import hashlib

class VectorStore:
    """Local JSON-based vector store for policy chunks."""
    
    def __init__(self, storage_path: str = "./vector_storage/current_vectors.json"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
    
    def save(self, chunks: List[Dict]):
        """Save chunk embeddings and metadata to JSON."""
        with open(self.storage_path, 'w') as f:
            json.dump(chunks, f, indent=2)
    
    def load(self) -> List[Dict]:
        """Load chunk embeddings and metadata from JSON."""
        if self.storage_path.exists():
            with open(self.storage_path, 'r') as f:
                return json.load(f)
        return []
    
    def clear(self):
        """Clear the vector store."""
        if self.storage_path.exists():
            self.storage_path.unlink()


class Embeddings:
    """Embedding generator using deterministic hashing (demo) or Google Gemini."""
    
    EMBEDDING_DIM = 768
    
    @staticmethod
    def generate_mock_embedding(text: str, dim: int = EMBEDDING_DIM) -> List[float]:
        """
        Generate deterministic embedding using text hash.
        Production implementation would use Google text-embedding-004.
        """
        # Create stable hash for the text
        hash_obj = hashlib.sha256(text.lower().strip().encode())
        hash_int = int(hash_obj.hexdigest(), 16)
        
        # Use hash as seed for reproducible random vector
        np.random.seed(hash_int % (2**31))
        embedding = np.random.randn(dim).astype(np.float32)
        
        # Normalize to unit vector
        norm = np.linalg.norm(embedding)
        embedding = embedding / (norm + 1e-10)
        
        return embedding.tolist()
    
    @staticmethod
    def generate_embedding_google(text: str, api_key: str = None) -> List[float]:
        """
        Generate embedding using Google Generative AI text-embedding-004.
        To be used in production.
        """
        # Placeholder - will be implemented with actual Google API
        # For now, use mock embedding
        return Embeddings.generate_mock_embedding(text)


class RAGRetriever:
    """Retrieves relevant chunks from vector store using semantic similarity."""
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
    
    @staticmethod
    def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 < 1e-10 or norm2 < 1e-10:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
    
    def retrieve(self, query: str, top_k: int = 5, min_similarity: float = 0.0) -> List[Dict]:
        """
        Retrieve top-k most similar chunks to the query.
        """
        chunks = self.vector_store.load()
        if not chunks:
            return []
        
        # Generate query embedding
        query_embedding = Embeddings.generate_mock_embedding(query)
        query_vec = np.array(query_embedding)
        
        # Score all chunks
        scored_chunks = []
        for chunk in chunks:
            chunk_vec = np.array(chunk.get("embedding", []))
            if len(chunk_vec) == 0:
                continue
            
            similarity = self.cosine_similarity(query_vec, chunk_vec)
            
            if similarity >= min_similarity:
                scored_chunks.append({
                    "text": chunk.get("text", ""),
                    "similarity": float(similarity),
                    "page": chunk.get("page", "unknown"),
                    "section": chunk.get("section", ""),
                    "chunk_id": chunk.get("id", -1),
                })
        
        # Sort by similarity and return top-k
        scored_chunks.sort(key=lambda x: x["similarity"], reverse=True)
        return scored_chunks[:top_k]


class ContextBuilder:
    """Builds augmented context from retrieved chunks."""
    
    @staticmethod
    def build_context(retrieved_chunks: List[Dict]) -> str:
        """
        Build augmented context string from retrieved chunks.
        Format: [Page X, Section Y] chunk text
        """
        if not retrieved_chunks:
            return ""
        
        context_parts = []
        for chunk in retrieved_chunks:
            page = chunk.get("page", "unknown")
            section = chunk.get("section", "")
            text = chunk.get("text", "")
            
            header = f"[Page {page}"
            if section:
                header += f", {section}"
            header += "]"
            
            context_parts.append(f"{header}\n{text}")
        
        return "\n\n".join(context_parts)
    
    @staticmethod
    def build_system_prompt() -> str:
        """
        Build the system prompt for the LLM.
        This ensures responses are grounded in the policy document.
        """
        return """You are a professional medical insurance assistant.

Use ONLY the provided policy context to answer the user's question.
If the answer is not present in the context, respond with:
"I'm sorry, this information is not available in the provided policy document."

Always:
- Be concise and factual
- Use insurance-appropriate language
- Cite the relevant section or page number when possible
- Never guess or hallucinate
- Never use external knowledge about insurance in general"""


class RAGPipeline:
    """Complete RAG pipeline orchestrating retrieval and generation."""
    
    def __init__(self, vector_store: VectorStore = None):
        self.vector_store = vector_store or VectorStore()
        self.retriever = RAGRetriever(self.vector_store)
        self.context_builder = ContextBuilder()
    
    def process_query(self, query: str, top_k: int = 5) -> Tuple[str, List[Dict]]:
        """
        Process user query through RAG pipeline.
        Returns: (augmented_context, retrieved_chunks)
        """
        # Retrieve relevant chunks
        retrieved_chunks = self.retriever.retrieve(query, top_k=top_k)
        
        # Build augmented context
        context = self.context_builder.build_context(retrieved_chunks)
        
        return context, retrieved_chunks
    
    def get_system_prompt(self) -> str:
        """Get the system prompt for the LLM."""
        return self.context_builder.build_system_prompt()
