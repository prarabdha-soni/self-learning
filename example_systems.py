"""
Example: Using all 4 new systems
RAG, Monitoring, Tools, Knowledge Graph
"""

import asyncio
from apps.rag.retriever import RAGRetriever
from apps.monitoring.logger import Logger, Metrics
from apps.tools.registry import default_registry
from apps.knowledge.graph import SimpleKnowledgeGraph


async def main():
    print("=" * 60)
    print("🚀 AI Systems Example")
    print("=" * 60)
    
    # 1. RAG SYSTEM
    print("\n1️⃣ RAG SYSTEM - Retrieve Augmented Generation")
    print("-" * 60)
    
    rag = RAGRetriever()
    
    # Add sample documents
    sample_docs = [
        "Python is a programming language created by Guido van Rossum.",
        "Machine learning is a subset of artificial intelligence.",
        "FastAPI is a modern web framework for building APIs.",
        "Vector databases store embeddings for semantic search.",
    ]
    
    print("Adding documents to RAG...")
    await rag.batch_add_documents(sample_docs)
    print("✓ Documents added")
    
    # Retrieve
    query = "What is machine learning?"
    print(f"\nQuery: {query}")
    results = await rag.retrieve(query, top_k=2)
    print(f"Retrieved {len(results)} documents:")
    for doc in results:
        print(f"  - {doc}")
    
    # 2. MONITORING SYSTEM
    print("\n\n2️⃣ MONITORING SYSTEM - Logging & Metrics")
    print("-" * 60)
    
    logger = Logger("example")
    metrics = Metrics()
    
    logger.info("Starting example", {"version": "1.0"})
    logger.warning("This is a warning", {"level": "medium"})
    
    # Record metrics
    metrics.record("latency", 145.5, {"endpoint": "/query"})
    metrics.record("latency", 123.8, {"endpoint": "/query"})
    metrics.record("latency", 156.2, {"endpoint": "/query"})
    
    print("✓ Logging configured")
    print("✓ Metrics recorded")
    
    stats = metrics.get_stats("latency")
    print(f"\nLatency stats: {stats}")
    
    # 3. TOOL INTEGRATION
    print("\n\n3️⃣ TOOL INTEGRATION - Use Tools")
    print("-" * 60)
    
    # List available tools
    tools = default_registry.list_tools()
    print("Available tools:")
    for tool in tools:
        print(f"  - {tool['name']}: {tool['description']}")
    
    # Use calculator tool
    result = await default_registry.execute_tool(
        "calculator",
        expression="2 + 2 * 3"
    )
    print(f"\nCalculator result: {result}")
    
    # Use web search tool
    result = await default_registry.execute_tool(
        "web_search",
        query="latest AI news"
    )
    print(f"Web search result: {result}")
    
    # 4. KNOWLEDGE GRAPH
    print("\n\n4️⃣ KNOWLEDGE GRAPH - Entity & Relationships")
    print("-" * 60)
    
    kg = SimpleKnowledgeGraph()
    
    # Add entities
    print("Adding entities...")
    
    py = kg.add_entity("python", "Python", "ProgrammingLanguage")
    ml = kg.add_entity("ml", "Machine Learning", "TechField")
    ai = kg.add_entity("ai", "Artificial Intelligence", "TechField")
    
    print(f"Added {len(kg.entities)} entities")
    
    # Add relationships
    print("Adding relationships...")
    
    kg.add_relationship("ml", "ai", "is_subset_of")
    kg.add_relationship("python", "ml", "used_for")
    kg.add_relationship("python", "ai", "used_for")
    
    print(f"Added {len(kg.relationships)} relationships")
    
    # Query relationships
    print("\nPython related entities:")
    related = kg.get_related_entities("python")
    for entity in related:
        print(f"  - {entity.name} ({entity.type})")
    
    # Find path
    print("\nPath from Python to AI:")
    path = kg.find_path("python", "ai")
    if path:
        path_str = " → ".join([e.name for e in path])
        print(f"  {path_str}")
    
    # Export graph
    graph_data = kg.to_dict()
    print(f"\nGraph: {len(graph_data['entities'])} entities, {len(graph_data['relationships'])} relationships")
    
    print("\n" + "=" * 60)
    print("✨ All 4 systems working!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
