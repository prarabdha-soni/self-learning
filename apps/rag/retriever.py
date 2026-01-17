"""
Simple RAG Retriever - Base implementation
"""

from typing import List, Dict, Any
import numpy as np
from models.embeddings import EmbeddingModel
from memory.vector.store import VectorStore


class RAGRetriever:
    """Basic RAG retriever with embedding + reranking"""
    
    def __init__(self):
        self.embedding_model = EmbeddingModel()
        self.vector_store = VectorStore()
    
    async def retrieve(
        self, 
        query: str, 
        top_k: int = 5,
        threshold: float = 0.0
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for query
        
        Args:
            query: Search query
            top_k: Number of results to return
            threshold: Similarity threshold
            
        Returns:
            List of relevant documents
        """
        # Embed query
        query_embedding = self.embedding_model.encode(query)
        
        # Search vector store
        results = await self.vector_store.search(
            query_embedding,
            top_k=top_k,
            threshold=threshold
        )
        
        return results
    
    async def add_document(self, text: str, metadata: Dict = None):
        """Add document to vector store"""
        embedding = self.embedding_model.encode(text)
        await self.vector_store.add(
            embedding,
            text,
            metadata or {}
        )
    
    async def batch_add_documents(self, texts: List[str]):
        """Add multiple documents"""
        for text in texts:
            await self.add_document(text)


class SimpleChunker:
    """Simple document chunker"""
    
    @staticmethod
    def chunk_by_sentences(text: str, chunk_size: int = 3) -> List[str]:
        """Chunk text by sentences"""
        sentences = text.split('. ')
        chunks = []
        
        for i in range(0, len(sentences), chunk_size):
            chunk = '. '.join(sentences[i:i+chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
    
    @staticmethod
    def chunk_by_lines(text: str, lines_per_chunk: int = 5) -> List[str]:
        """Chunk text by lines"""
        lines = text.split('\n')
        chunks = []
        
        for i in range(0, len(lines), lines_per_chunk):
            chunk = '\n'.join(lines[i:i+lines_per_chunk])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
