"""
FastAPI Main Application - Main API endpoint
"""

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

from models.llm_router import LLMRouter, LLMProvider
from models.embeddings import EmbeddingModel
from models.reranker import RerankerModel
from memory.vector.store import VectorStore
from memory.graph.store import GraphStore
from apps.agents.planner import PlannerAgent
from apps.agents.researcher import ResearcherAgent
from apps.agents.analyst import AnalystAgent
from apps.evaluator.core import EvalCore
from eval.cost import CostTracker
from apps.rag.retriever import RAGRetriever
from apps.monitoring.logger import Logger, Metrics, RequestMetrics
from apps.tools.registry import default_registry as tool_registry
from apps.knowledge.graph import SimpleKnowledgeGraph

app = FastAPI(title="Self-Learning AI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

llm_router = LLMRouter()
embedding_model = EmbeddingModel()
reranker = RerankerModel()
vector_store = VectorStore()
graph_store = GraphStore()
planner_agent = PlannerAgent()
researcher_agent = ResearcherAgent()
analyst_agent = AnalystAgent()
eval_core = EvalCore()
cost_tracker = CostTracker()

# New systems
rag_retriever = RAGRetriever()
logger = Logger("api")
metrics = Metrics()
request_metrics = RequestMetrics()
knowledge_graph = SimpleKnowledgeGraph()


class QueryRequest(BaseModel):
    query: str
    use_memory: bool = True
    agent_type: Optional[str] = None
    provider: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2000


class PlanRequest(BaseModel):
    goal: str
    context: Optional[str] = None
    use_memory: bool = True


class ResearchRequest(BaseModel):
    topic: str
    depth: str = "medium"
    use_memory: bool = True
    use_external: bool = True


class AnalysisRequest(BaseModel):
    data: Any
    analysis_type: str = "general"
    context: Optional[str] = None
    use_memory: bool = True


class VectorSearchRequest(BaseModel):
    query: str
    top_k: int = 10
    memory_type: Optional[str] = None
    threshold: float = 0.0


class GraphQueryRequest(BaseModel):
    cypher_query: str
    parameters: Optional[Dict[str, Any]] = None


class EvaluationRequest(BaseModel):
    response: str
    reference: Optional[str] = None
    context: Optional[List[str]] = None


class RAGRequest(BaseModel):
    query: str
    top_k: int = 5
    threshold: float = 0.0


class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any]


class EntityRequest(BaseModel):
    id: str
    name: str
    entity_type: str
    properties: Optional[Dict] = None


class RelationshipRequest(BaseModel):
    source_id: str
    target_id: str
    relation_type: str
    properties: Optional[Dict] = None



@app.get("/")
async def root():
    return {
        "message": "Self-Learning AI API",
        "version": "1.0.0",
        "endpoints": {
            "query": "/api/v1/query",
            "agents": {
                "plan": "/api/v1/agents/plan",
                "research": "/api/v1/agents/research",
                "analyze": "/api/v1/agents/analyze"
            },
            "memory": {
                "vector_search": "/api/v1/memory/vector/search",
                "graph_query": "/api/v1/memory/graph/query"
            },
            "evaluation": {
                "evaluate": "/api/v1/eval/evaluate",
                "cost": "/api/v1/eval/cost"
            }
        }
    }


@app.post("/api/v1/query")
async def query(request: QueryRequest):
    """Main query endpoint"""
    try:
        provider = LLMProvider(request.provider) if request.provider else None
        
        if request.agent_type == "planner":
            result = await planner_agent.create_plan(request.query, use_memory=request.use_memory)
        elif request.agent_type == "researcher":
            result = await researcher_agent.research(request.query, use_memory=request.use_memory)
        elif request.agent_type == "analyst":
            result = await analyst_agent.analyze(request.query, use_memory=request.use_memory)
        else:
            context = []
            if request.use_memory:
                query_embedding = embedding_model.encode(request.query)
                memories = vector_store.search(
                    query_embedding=query_embedding.tolist(),
                    top_k=5
                )
                context = [m["content"] for m in memories]
            
            context_text = "\n\n".join(context) if context else None
            system_prompt = "You are a helpful AI assistant with access to a knowledge base."
            
            response = await llm_router.generate(
                prompt=request.query,
                provider=provider,
                system_prompt=system_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens
            )
            
            result = {
                "response": response["content"],
                "provider": response["provider"],
                "model": response["model"],
                "usage": response.get("usage", {}),
                "context_used": len(context) > 0
            }
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/agents/plan")
async def create_plan(request: PlanRequest):
    """Create a plan using Planner agent"""
    try:
        plan = await planner_agent.create_plan(
            request.goal,
            context=request.context,
            use_memory=request.use_memory
        )
        return plan
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/agents/research")
async def research(request: ResearchRequest):
    """Conduct research using Researcher agent"""
    try:
        results = await researcher_agent.research(
            request.topic,
            depth=request.depth,
            use_memory=request.use_memory,
            use_external=request.use_external
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/agents/analyze")
async def analyze(request: AnalysisRequest):
    """Analyze data using Analyst agent"""
    try:
        analysis = await analyst_agent.analyze(
            request.data,
            analysis_type=request.analysis_type,
            context=request.context,
            use_memory=request.use_memory
        )
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/memory/vector/search")
async def vector_search(request: VectorSearchRequest):
    """Search vector memory"""
    try:
        query_embedding = embedding_model.encode(request.query)
        results = vector_store.search(
            query_embedding=query_embedding.tolist(),
            top_k=request.top_k,
            memory_type=request.memory_type,
            threshold=request.threshold
        )
        return {"results": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/memory/graph/query")
async def graph_query(request: GraphQueryRequest):
    """Query graph memory"""
    try:
        results = graph_store.query(
            request.cypher_query,
            parameters=request.parameters or {}
        )
        return {"results": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/eval/evaluate")
async def evaluate(request: EvaluationRequest):
    """Evaluate a response"""
    try:
        result = await eval_core.evaluate_response(
            request.response,
            reference=request.reference,
            context=request.context
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/eval/cost")
async def get_cost_stats(days: int = 7):
    """Get cost statistics"""
    try:
        stats = cost_tracker.get_usage_stats()
        daily_costs = cost_tracker.get_daily_costs(days)
        return {
            "stats": stats,
            "daily_costs": daily_costs
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "vector_store": "connected" if vector_store.conn else "disconnected",
            "graph_store": "connected" if graph_store.driver else "disconnected"
        }
    }


# ===== NEW ENDPOINTS: RAG, Monitoring, Tools, Knowledge Graph =====

@app.post("/api/v1/rag/retrieve")
async def rag_retrieve(request: RAGRequest):
    """RAG: Retrieve relevant documents"""
    try:
        logger.info("RAG retrieve", {"query": request.query})
        results = await rag_retriever.retrieve(
            request.query,
            top_k=request.top_k,
            threshold=request.threshold
        )
        logger.info("RAG retrieve success", {"results_count": len(results)})
        return {"documents": results, "count": len(results)}
    except Exception as e:
        logger.error("RAG retrieve failed", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/tools/execute")
async def execute_tool(request: ToolRequest):
    """Execute a tool"""
    try:
        logger.info("Tool execute", {"tool": request.tool_name, "params": request.parameters})
        result = await tool_registry.execute_tool(
            request.tool_name,
            **request.parameters
        )
        logger.info("Tool execute success", {"result": result})
        return {"result": result}
    except Exception as e:
        logger.error("Tool execute failed", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/tools/list")
async def list_tools():
    """List available tools"""
    try:
        tools = tool_registry.list_tools()
        logger.info("Tools listed", {"count": len(tools)})
        return {"tools": tools, "count": len(tools)}
    except Exception as e:
        logger.error("Failed to list tools", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/knowledge/entity")
async def add_entity(request: EntityRequest):
    """Add entity to knowledge graph"""
    try:
        entity = knowledge_graph.add_entity(
            request.id,
            request.name,
            request.entity_type,
            **(request.properties or {})
        )
        logger.info("Entity added", {"entity_id": request.id, "entity_type": request.entity_type})
        return {"entity_id": entity.id, "name": entity.name, "type": entity.type}
    except Exception as e:
        logger.error("Failed to add entity", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/knowledge/relationship")
async def add_relationship(request: RelationshipRequest):
    """Add relationship to knowledge graph"""
    try:
        rel = knowledge_graph.add_relationship(
            request.source_id,
            request.target_id,
            request.relation_type,
            **(request.properties or {})
        )
        logger.info("Relationship added", {
            "source": request.source_id,
            "target": request.target_id,
            "type": request.relation_type
        })
        return {
            "source": rel.source.id,
            "target": rel.target.id,
            "type": rel.relation_type
        }
    except Exception as e:
        logger.error("Failed to add relationship", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/knowledge/entity/{entity_id}")
async def get_entity(entity_id: str):
    """Get entity details"""
    try:
        entity = knowledge_graph.get_entity(entity_id)
        if not entity:
            raise HTTPException(status_code=404, detail="Entity not found")
        
        related = knowledge_graph.get_related_entities(entity_id)
        return {
            "id": entity.id,
            "name": entity.name,
            "type": entity.type,
            "properties": entity.properties,
            "related_count": len(related)
        }
    except Exception as e:
        logger.error("Failed to get entity", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/knowledge/graph")
async def get_knowledge_graph():
    """Get entire knowledge graph"""
    try:
        graph_data = knowledge_graph.to_dict()
        logger.info("Knowledge graph exported", {
            "entities": len(graph_data["entities"]),
            "relationships": len(graph_data["relationships"])
        })
        return graph_data
    except Exception as e:
        logger.error("Failed to export knowledge graph", error=e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/metrics/summary")
async def metrics_summary():
    """Get metrics summary"""
    try:
        stats = {}
        for metric_name in ["request_latency"]:
            stats[metric_name] = metrics.get_stats(metric_name)
        
        logger.info("Metrics summary", stats)
        return {"metrics": stats}
    except Exception as e:
        logger.error("Failed to get metrics", error=e)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

