"""
Vector Store - In-memory implementation for semantic search
Falls back to simple dict-based storage when PostgreSQL unavailable
"""

import os
from typing import List, Dict, Any, Optional
import numpy as np
from memory.schemas.memory import Memory, MemoryType


class VectorStore:
    """
    Vector store using in-memory storage (fallback when DB unavailable)
    """
    
    def __init__(self, connection_string: str = None):
        self.connection_string = connection_string
        self.vectors: Dict[str, np.ndarray] = {}
        self.texts: Dict[str, str] = {}
        self.metadata: Dict[str, Dict] = {}
        self.next_id = 0
    
    def _connect(self):
        """No-op for in-memory store"""
        pass
    
    def initialize(self):
        """Initialize storage (no-op for in-memory)"""
        pass
    
    async def add(self, embedding: np.ndarray, text: str, metadata: Dict = None) -> str:
        """Add vector to store"""
        doc_id = str(self.next_id)
        self.next_id += 1
        self.vectors[doc_id] = embedding
        self.texts[doc_id] = text
        self.metadata[doc_id] = metadata or {}
        return doc_id
    
    async def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 10,
        threshold: float = 0.0
    ) -> List[tuple]:
        """
        Search for similar vectors using cosine similarity
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            threshold: Minimum similarity threshold
            
        Returns:
            List of (text, similarity_score, metadata) tuples
        """
        if not self.vectors:
            return []
        
        similarities = []
        
        for doc_id, embedding in self.vectors.items():
            # Cosine similarity
            sim = np.dot(query_embedding, embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(embedding) + 1e-8
            )
            
            if sim >= threshold:
                similarities.append((
                    self.texts[doc_id],
                    float(sim),
                    self.metadata[doc_id]
                ))
        
        # Sort by similarity score
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    async def delete(self, doc_id: str) -> bool:
        """Delete a document"""
        if doc_id in self.vectors:
            del self.vectors[doc_id]
            del self.texts[doc_id]
            del self.metadata[doc_id]
            return True
        return False
    
    def close(self):
        """Close store (no-op for in-memory)"""
        pass


