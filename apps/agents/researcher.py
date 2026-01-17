"""
Researcher Agent - Conducts research on topics
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from models.llm_router import LLMRouter, LLMProvider
from models.embeddings import EmbeddingModel
from models.reranker import RerankerModel
from memory.vector.store import VectorStore
from memory.graph.store import GraphStore
from ingestion.news import NewsIngester
from ingestion.google_trends import GoogleTrendsIngester


class ResearcherAgent:
    """
    Agent that conducts research on topics using multiple sources
    """
    
    def __init__(self):
        self.llm_router = LLMRouter()
        self.embedding_model = EmbeddingModel()
        self.reranker = RerankerModel()
        self.vector_store = VectorStore()
        self.graph_store = GraphStore()
        self.news_ingester = NewsIngester()
        self.trends_ingester = GoogleTrendsIngester()
    
    async def research(
        self,
        topic: str,
        depth: str = "medium",
        use_memory: bool = True,
        use_external: bool = True
    ) -> Dict[str, Any]:
        """
        Conduct research on a topic
        
        Args:
            topic: Research topic
            depth: Research depth (shallow, medium, deep)
            use_memory: Whether to use stored memories
            use_external: Whether to fetch external data
            
        Returns:
            Research results with sources and insights
        """
        results = {
            "topic": topic,
            "sources": [],
            "key_findings": [],
            "summary": "",
            "related_topics": []
        }
        
        memory_results = []
        if use_memory:
            memory_results = self._search_memory(topic)
            results["sources"].extend([{"type": "memory", "content": m["content"]} for m in memory_results])
        
        external_results = []
        if use_external:
            external_results = await self._fetch_external_data(topic, depth)
            results["sources"].extend(external_results)
        
        all_content = [m["content"] for m in memory_results] + [r["content"] for r in external_results]
        
        if all_content:
            insights = await self._generate_insights(topic, all_content)
            results["key_findings"] = insights.get("findings", [])
            results["summary"] = insights.get("summary", "")
            results["related_topics"] = insights.get("related_topics", [])
        
        if use_memory:
            self._store_research(topic, results)
        
        return results
    
    def _search_memory(self, topic: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Search memory for relevant information"""
        query_embedding = self.embedding_model.encode(topic)
        
        memories = self.vector_store.search(
            query_embedding=query_embedding.tolist(),
            top_k=top_k
        )
        
        if memories and len(memories) > 1:
            documents = [m["content"] for m in memories]
            reranked = self.reranker.rerank(topic, documents, top_k=min(top_k, len(documents)))
            memories = [memories[idx] for idx, _, _ in reranked]
        
        return memories
    
    async def _fetch_external_data(self, topic: str, depth: str) -> List[Dict[str, Any]]:
        """Fetch external data from various sources"""
        results = []
        
        try:
            news_memories = self.news_ingester.ingest(topics=[topic], limit_per_topic=5)
            for memory in news_memories:
                results.append({
                    "type": "news",
                    "content": memory.content,
                    "metadata": memory.metadata.dict()
                })
        except Exception as e:
            print(f"Error fetching news: {e}")
        
        try:
            trends_memories = self.trends_ingester.ingest(limit=5)
            for memory in trends_memories:
                if topic.lower() in memory.content.lower():
                    results.append({
                        "type": "trends",
                        "content": memory.content,
                        "metadata": memory.metadata.dict()
                    })
        except Exception as e:
            print(f"Error fetching trends: {e}")
        
        return results
    
    async def _generate_insights(
        self,
        topic: str,
        sources: List[str]
    ) -> Dict[str, Any]:
        """Generate insights from research sources"""
        sources_text = "\n\n---\n\n".join(sources[:10])
        
        system_prompt = """You are an expert researcher. Analyze information from multiple sources and extract key insights, findings, and related topics."""
        
        prompt = f"""Research Topic: {topic}

Sources:
{sources_text}

Analyze the information and provide:
1. Key findings (3-5 bullet points)
2. Comprehensive summary
3. Related topics worth exploring

Format as JSON:
{{
    "findings": ["finding1", "finding2", ...],
    "summary": "...",
    "related_topics": ["topic1", "topic2", ...]
}}"""

        response = await self.llm_router.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            provider=LLMProvider.QWEN,
            temperature=0.7,
            max_tokens=1500
        )
        
        import json
        try:
            return json.loads(response["content"])
        except:
            return {
                "findings": [],
                "summary": response["content"],
                "related_topics": []
            }
    
    def _store_research(self, topic: str, results: Dict[str, Any]):
        """Store research results in memory"""
        from memory.schemas.memory import Memory, MemoryType, MemoryMetadata
        
        content = f"Research on: {topic}\n\n"
        content += f"Summary: {results.get('summary', '')}\n\n"
        content += "Key Findings:\n"
        for finding in results.get("key_findings", []):
            content += f"- {finding}\n"
        
        memory = Memory(
            content=content,
            memory_type=MemoryType.RESPONSE,
            metadata=MemoryMetadata(
                source="researcher",
                tags=["research", topic.lower()],
                additional_data={"results": results}
            )
        )
        
        memory.embedding = self.embedding_model.encode(content).tolist()
        self.vector_store.add_memory(memory)
