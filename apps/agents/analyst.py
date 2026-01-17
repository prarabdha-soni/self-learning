"""
Analyst Agent - Analyzes data and provides insights
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from models.llm_router import LLMRouter, LLMProvider
from models.embeddings import EmbeddingModel
from memory.vector.store import VectorStore
from memory.graph.store import GraphStore


class AnalystAgent:
    """
    Agent that analyzes data and provides insights
    """
    
    def __init__(self):
        self.llm_router = LLMRouter()
        self.embedding_model = EmbeddingModel()
        self.vector_store = VectorStore()
        self.graph_store = GraphStore()
    
    async def analyze(
        self,
        data: Any,
        analysis_type: str = "general",
        context: Optional[str] = None,
        use_memory: bool = True
    ) -> Dict[str, Any]:
        """
        Analyze data and provide insights
        
        Args:
            data: Data to analyze (can be text, dict, list, etc.)
            analysis_type: Type of analysis (general, trends, patterns, sentiment, etc.)
            context: Optional context information
            use_memory: Whether to use stored memories for comparison
            
        Returns:
            Analysis results with insights and recommendations
        """
        data_str = self._format_data(data)
        
        relevant_memories = []
        if use_memory:
            relevant_memories = self._retrieve_relevant_memories(data_str)
        
        memory_context = "\n".join([m["content"] for m in relevant_memories[:5]])
        
        system_prompt = f"""You are an expert data analyst. Analyze data and provide actionable insights based on the analysis type: {analysis_type}."""
        
        # Build context parts separately to avoid nested f-string issues
        context_parts = []
        if memory_context:
            context_parts.append(f"Relevant context from memory:\n{memory_context}")
        if context:
            context_parts.append(f"Additional context:\n{context}")
        
        context_section = "\n\n".join(context_parts) if context_parts else ""
        
        json_structure = """{
    "observations": ["obs1", "obs2", ...],
    "patterns": ["pattern1", "pattern2", ...],
    "statistics": {},
    "anomalies": ["anomaly1", ...],
    "recommendations": ["rec1", "rec2", ...],
    "confidence": 0.0-1.0
}"""
        
        prompt = f"""Analysis Type: {analysis_type}

Data to Analyze:
{data_str}

{context_section}

Provide a comprehensive analysis including:
1. Key observations
2. Patterns and trends identified
3. Statistical insights (if applicable)
4. Anomalies or outliers
5. Actionable recommendations

Format as JSON:
{json_structure}"""

        response = await self.llm_router.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            provider=LLMProvider.QWEN,
            temperature=0.5,
            max_tokens=2000
        )
        
        import json
        try:
            analysis = json.loads(response["content"])
        except:
            analysis = {
                "observations": [],
                "patterns": [],
                "statistics": {},
                "anomalies": [],
                "recommendations": [],
                "confidence": 0.5,
                "raw_text": response["content"]
            }
        
        analysis["analysis_type"] = analysis_type
        analysis["timestamp"] = datetime.utcnow().isoformat()
        
        if use_memory:
            self._store_analysis(data_str, analysis)
        
        return analysis
    
    def _format_data(self, data: Any) -> str:
        """Format data for analysis"""
        if isinstance(data, str):
            return data
        elif isinstance(data, dict):
            import json
            return json.dumps(data, indent=2)
        elif isinstance(data, list):
            return "\n".join([str(item) for item in data])
        else:
            return str(data)
    
    def _retrieve_relevant_memories(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant memories for analysis"""
        query_embedding = self.embedding_model.encode(query)
        
        return self.vector_store.search(
            query_embedding=query_embedding.tolist(),
            top_k=10
        )
    
    def _store_analysis(self, data: str, analysis: Dict[str, Any]):
        """Store analysis results in memory"""
        from memory.schemas.memory import Memory, MemoryType, MemoryMetadata
        
        content = f"Analysis Results:\n\n"
        content += f"Type: {analysis.get('analysis_type', 'general')}\n\n"
        content += "Observations:\n"
        for obs in analysis.get("observations", []):
            content += f"- {obs}\n"
        content += "\nRecommendations:\n"
        for rec in analysis.get("recommendations", []):
            content += f"- {rec}\n"
        
        memory = Memory(
            content=content,
            memory_type=MemoryType.RESPONSE,
            metadata=MemoryMetadata(
                source="analyst",
                tags=["analysis", analysis.get("analysis_type", "general").lower()],
                additional_data={"analysis": analysis}
            )
        )
        
        memory.embedding = self.embedding_model.encode(content).tolist()
        self.vector_store.add_memory(memory)
    
    async def compare_analyses(
        self,
        analysis1: Dict[str, Any],
        analysis2: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compare two analyses"""
        prompt = f"""Compare two analyses and identify:
1. Similarities
2. Differences
3. Which analysis is more comprehensive
4. Combined insights

Analysis 1:
{self._format_data(analysis1)}

Analysis 2:
{self._format_data(analysis2)}

Format as JSON with keys: similarities, differences, better_analysis, combined_insights."""

        response = await self.llm_router.generate(
            prompt=prompt,
            provider=LLMProvider.QWEN,
            temperature=0.5,
            max_tokens=1500
        )
        
        import json
        try:
            return json.loads(response["content"])
        except:
            return {"comparison": response["content"]}
