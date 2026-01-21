# backend/pdf_processor.py

"""
PDF Processing Module
Handles PDF extraction, chunking, and embedding generation
"""

import PyPDF2
from pathlib import Path
from typing import List, Dict, Tuple
import re

class PDFProcessor:
    """Process PDF files and extract structured content."""
    
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def extract_text_with_metadata(self, pdf_path: str) -> Tuple[str, Dict]:
        """
        Extract text from PDF and return with metadata.
        Returns: (text, metadata)
        """
        metadata = {
            "filename": Path(pdf_path).name,
            "num_pages": 0,
            "sections": [],
        }
        
        text = ""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                metadata["num_pages"] = len(pdf_reader.pages)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    page_text = page.extract_text()
                    
                    # Add page marker for tracking
                    text += f"\n[Page {page_num + 1}]\n"
                    text += page_text
        
        except Exception as e:
            raise ValueError(f"Error reading PDF: {str(e)}")
        
        return text, metadata
    
    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.
        Chunk size: 1000 chars, Overlap: 200 chars
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunk = text[start:end]
            
            # Clean up chunk boundaries
            if end < len(text):
                # Try to break at sentence boundary
                last_period = chunk.rfind('.')
                if last_period > len(chunk) // 2:
                    end = start + last_period + 1
                    chunk = text[start:end]
            
            if chunk.strip():
                chunks.append(chunk)
            
            start = end - self.overlap
        
        return chunks
    
    def extract_sections(self, text: str) -> Dict[str, List[int]]:
        """
        Extract section headers and their positions in the text.
        Useful for organizing retrieved chunks by section.
        """
        sections = {}
        
        # Common insurance policy section patterns
        patterns = [
            r'Coverage\s*(?:Details|Terms|Conditions)?',
            r'Exclusions?',
            r'Waiting Period',
            r'Claims?\s*(?:Process|Procedures)?',
            r'Definitions?',
            r'Premium',
            r'Deductible',
            r'Co-?Insurance',
            r'Benefits?',
            r'Terms\s*(?:and\s*Conditions)?',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                section_name = text[match.start():match.end()]
                if section_name not in sections:
                    sections[section_name] = []
                sections[section_name].append(match.start())
        
        return sections
    
    def process_pdf(self, pdf_path: str, embeddings_generator=None) -> List[Dict]:
        """
        Complete PDF processing pipeline.
        Returns list of chunk dictionaries with text, embedding, and metadata.
        """
        # Extract text
        text, metadata = self.extract_text_with_metadata(pdf_path)
        
        # Extract sections
        sections = self.extract_sections(text)
        
        # Chunk text
        chunks = self.chunk_text(text)
        
        # Process chunks with embeddings
        processed_chunks = []
        for i, chunk_text in enumerate(chunks):
            # Determine which page this chunk belongs to
            page_num = 1
            if "[Page" in chunk_text:
                try:
                    page_num = int(chunk_text.split("[Page")[1].split("]")[0])
                except:
                    pass
            
            # Find relevant section
            section = "General"
            for section_name, positions in sections.items():
                for pos in positions:
                    if pos <= text.find(chunk_text) + len(chunk_text) // 2:
                        section = section_name
            
            # Generate embedding (using mock for now)
            from rag_pipeline import Embeddings
            embedding = Embeddings.generate_mock_embedding(chunk_text)
            
            chunk_dict = {
                "id": i,
                "text": chunk_text,
                "embedding": embedding,
                "page": str(page_num),
                "section": section,
                "filename": metadata["filename"],
            }
            
            processed_chunks.append(chunk_dict)
        
        return processed_chunks
