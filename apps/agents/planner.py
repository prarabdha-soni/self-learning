"""
Planner Agent - Creates structured plans for complex tasks
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from models.llm_router import LLMRouter, LLMProvider
from memory.vector.store import VectorStore
from memory.graph.store import GraphStore


class PlannerAgent:
    """
    Agent that creates detailed plans for complex tasks
    """
    
    def __init__(self):
        self.llm_router = LLMRouter()
        self.vector_store = VectorStore()
        self.graph_store = GraphStore()
    
    async def create_plan(
        self,
        goal: str,
        context: Optional[str] = None,
        use_memory: bool = True
    ) -> Dict[str, Any]:
        """
        Create a structured plan for achieving a goal
        
        Args:
            goal: Goal to achieve
            context: Optional context information
            use_memory: Whether to use memory for planning
            
        Returns:
            Structured plan with steps and timeline
        """
        relevant_memories = []
        if use_memory:
            relevant_memories = self._retrieve_relevant_memories(goal)
        
        memory_context = "\n".join([m["content"] for m in relevant_memories[:5]])
        
        system_prompt = """You are an expert planner. Create detailed, actionable plans for complex tasks.
Break down goals into clear steps with dependencies, timelines, and required resources."""
        
        # Build context parts separately to avoid nested f-string issues
        context_parts = []
        if memory_context:
            context_parts.append(f"Context from memory:\n{memory_context}")
        if context:
            context_parts.append(f"Additional context:\n{context}")
        
        context_section = "\n\n".join(context_parts) if context_parts else ""
        
        json_structure = """{
    "objective": "...",
    "steps": [
        {
            "step_number": 1,
            "description": "...",
            "dependencies": [],
            "estimated_time": "...",
            "resources": []
        }
    ],
    "timeline": "...",
    "risks": []
}"""
        
        prompt = f"""Goal: {goal}

{context_section}

Create a detailed plan with:
1. Main objective
2. Breakdown into 3-7 steps
3. Dependencies between steps
4. Estimated timeline
5. Required resources
6. Potential risks and mitigation

Format as JSON with structure:
{json_structure}"""

        response = await self.llm_router.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            provider=LLMProvider.QWEN,
            temperature=0.7,
            max_tokens=2000
        )
        
        import json
        try:
            plan = json.loads(response["content"])
        except:
            plan = self._parse_plan_text(response["content"])
        
        plan["goal"] = goal
        plan["created_at"] = str(datetime.utcnow())
        
        if use_memory:
            self._store_plan(goal, plan)
        
        return plan
    
    def _retrieve_relevant_memories(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant memories for planning"""
        from models.embeddings import EmbeddingModel
        
        embedding_model = EmbeddingModel()
        query_embedding = embedding_model.encode(query)
        
        return self.vector_store.search(
            query_embedding=query_embedding.tolist(),
            top_k=10
        )
    
    def _store_plan(self, goal: str, plan: Dict[str, Any]):
        """Store plan in memory"""
        from memory.schemas.memory import Memory, MemoryType, MemoryMetadata
        from datetime import datetime
        
        plan_content = f"Plan for: {goal}\n\n"
        plan_content += f"Objective: {plan.get('objective', '')}\n\n"
        plan_content += "Steps:\n"
        for step in plan.get("steps", []):
            plan_content += f"{step.get('step_number', '')}. {step.get('description', '')}\n"
        
        memory = Memory(
            content=plan_content,
            memory_type=MemoryType.CONTEXT,
            metadata=MemoryMetadata(
                source="planner",
                tags=["plan", goal.lower()],
                additional_data={"plan": plan}
            )
        )
        
        from models.embeddings import EmbeddingModel
        embedding_model = EmbeddingModel()
        memory.embedding = embedding_model.encode(plan_content).tolist()
        
        self.vector_store.add_memory(memory)
    
    def _parse_plan_text(self, text: str) -> Dict[str, Any]:
        """Parse plan from text if JSON parsing fails"""
        return {
            "objective": "Parsed from text",
            "steps": [],
            "timeline": "Unknown",
            "risks": [],
            "raw_text": text
        }
