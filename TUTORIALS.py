"""
TUTORIAL: Using Each Component Independently
Practical code examples for learning and debugging
"""

# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 1: DATA INGESTION
# ════════════════════════════════════════════════════════════════════════════

INGESTION_TUTORIAL = """
Learn how to ingest data from different sources

✓ What you'll learn:
  - Fetch news articles
  - Get stock data
  - Retrieve e-commerce products
  - Capture trends

Code Examples:
"""

def tutorial_ingestion():
    """Tutorial on ingestion module"""
    from ingestion.news import NewsIngester
    import asyncio
    
    async def main():
        ingester = NewsIngester()
        
        # Example 1: Fetch news
        docs = await ingester.fetch(sources=["technology"])
        print(f"Found {len(docs)} documents")
        
        for doc in docs[:1]:
            print(f"Title: {doc.get('title')}")
            print(f"Content: {doc.get('content')[:200]}...")
            print(f"Source: {doc.get('source')}")
    
    # asyncio.run(main())


# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 2: CHUNKING DOCUMENTS
# ════════════════════════════════════════════════════════════════════════════

CHUNKING_TUTORIAL = """
Learn how to split documents into chunks

✓ What you'll learn:
  - Split by sentences
  - Split by lines
  - Create overlapping windows
  - Preserve metadata

Code Examples:
"""

def tutorial_chunking():
    """Tutorial on chunking"""
    from apps.rag.retriever import SimpleChunker
    
    chunker = SimpleChunker()
    
    # Example 1: Chunk by sentences
    text = """
    Machine learning is a subset of artificial intelligence.
    It enables computers to learn from data without explicit programming.
    Neural networks are inspired by the human brain.
    Deep learning uses multiple layers in neural networks.
    """
    
    chunks = chunker.chunk_by_sentences(text, chunk_size=2)
    print(f"Created {len(chunks)} chunks:")
    for i, chunk in enumerate(chunks):
        print(f"  Chunk {i+1}: {chunk[:50]}...")
    
    # Example 2: Chunk by lines
    text_lines = "Line 1\nLine 2\nLine 3\nLine 4\nLine 5"
    chunks = chunker.chunk_by_lines(text_lines, lines_per_chunk=2)
    print(f"\nCreated {len(chunks)} line-based chunks:")
    for i, chunk in enumerate(chunks):
        print(f"  Chunk {i+1}: {chunk}")


# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 3: EMBEDDINGS
# ════════════════════════════════════════════════════════════════════════════

EMBEDDINGS_TUTORIAL = """
Learn how to convert text to vectors

✓ What you'll learn:
  - Encode single texts
  - Batch encode multiple texts
  - Compute similarity
  - Understand 384-dimensional vectors

Code Examples:
"""

def tutorial_embeddings():
    """Tutorial on embeddings"""
    from models.embeddings import EmbeddingModel
    import numpy as np
    
    embedding_model = EmbeddingModel()
    
    # Example 1: Single embedding
    text = "Machine learning is awesome"
    embedding = embedding_model.encode(text)
    print(f"Text: '{text}'")
    print(f"Embedding shape: {embedding.shape}")
    print(f"First 10 dimensions: {embedding[:10]}")
    
    # Example 2: Batch embeddings
    texts = [
        "Machine learning",
        "Deep learning",
        "Natural language processing",
        "Computer vision"
    ]
    embeddings = embedding_model.encode(texts)
    print(f"\nBatch encoded {len(texts)} texts")
    print(f"Embeddings shape: {embeddings.shape}")
    
    # Example 3: Compute similarity
    from sklearn.metrics.pairwise import cosine_similarity
    
    similarities = cosine_similarity([embeddings[0]], embeddings[1:])
    print(f"\nSimilarity of '{texts[0]}' to others:")
    for i, sim in enumerate(similarities[0]):
        print(f"  vs '{texts[i+1]}': {sim:.3f}")


# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 4: VECTOR STORE
# ════════════════════════════════════════════════════════════════════════════

VECTOR_STORE_TUTORIAL = """
Learn how to store and search embeddings

✓ What you'll learn:
  - Add documents to vector store
  - Search by embedding
  - Filter by metadata
  - Delete documents

Code Examples:
"""

def tutorial_vector_store():
    """Tutorial on vector store"""
    from memory.vector.store import VectorStore
    from models.embeddings import EmbeddingModel
    import asyncio
    
    async def main():
        store = VectorStore()
        embedding_model = EmbeddingModel()
        
        # Example 1: Add documents
        docs = [
            ("ML is AI subset", "Machine learning is a subset of AI"),
            ("DL uses neural nets", "Deep learning uses neural networks"),
            ("NLP processes text", "Natural language processing handles text")
        ]
        
        for doc_id, text in docs:
            emb = embedding_model.encode(text)
            await store.add(
                embedding=emb,
                text=text,
                metadata={"doc_id": doc_id}
            )
        
        print(f"Added {len(docs)} documents")
        
        # Example 2: Search
        query = "What is machine learning?"
        query_emb = embedding_model.encode(query)
        
        results = await store.search(query_emb, top_k=2)
        print(f"\nSearch results for '{query}':")
        for i, (text, score, meta) in enumerate(results):
            print(f"  {i+1}. {text} (score: {score:.3f})")
    
    # asyncio.run(main())


# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 5: RAG RETRIEVAL
# ════════════════════════════════════════════════════════════════════════════

RAG_TUTORIAL = """
Learn how to retrieve context using RAG

✓ What you'll learn:
  - Add documents to RAG
  - Retrieve relevant context
  - Control retrieval size
  - Use for prompt augmentation

Code Examples:
"""

def tutorial_rag():
    """Tutorial on RAG retriever"""
    from apps.rag.retriever import RAGRetriever
    import asyncio
    
    async def main():
        rag = RAGRetriever()
        
        # Example 1: Add documents
        documents = [
            "Python is a programming language",
            "Machine learning is AI",
            "Deep learning uses neural networks",
            "Natural language processing handles text"
        ]
        
        for doc in documents:
            await rag.add_document(doc)
        
        print(f"Added {len(documents)} documents to RAG")
        
        # Example 2: Retrieve context
        query = "What is machine learning about?"
        results = await rag.retrieve(query, top_k=2)
        
        print(f"\nRetrieved context for: '{query}'")
        for i, result in enumerate(results):
            print(f"  {i+1}. {result['text']} (score: {result['score']:.3f})")
        
        # Example 3: Create augmented prompt
        context = "\n".join([r['text'] for r in results])
        augmented_prompt = f"""Context:
{context}

Question: {query}

Answer:"""
        print(f"\nAugmented prompt:\n{augmented_prompt}")
    
    # asyncio.run(main())


# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 6: RERANKING
# ════════════════════════════════════════════════════════════════════════════

RERANKING_TUTORIAL = """
Learn how to rerank search results

✓ What you'll learn:
  - Score query-document pairs
  - Sort by relevance
  - Compare with embedding similarity
  - Optimize top-k results

Code Examples:
"""

def tutorial_reranking():
    """Tutorial on reranking"""
    from models.reranker import RerankerModel
    
    reranker = RerankerModel()
    
    query = "What is machine learning?"
    
    documents = [
        "Machine learning is a subset of artificial intelligence",
        "Coffee is a beverage made from roasted beans",
        "Deep learning uses multiple layers in neural networks",
        "The weather today is sunny",
        "ML algorithms learn patterns from data"
    ]
    
    # Rerank documents
    ranked = reranker.rerank(query, documents, top_k=3)
    
    print(f"Query: {query}\n")
    print("Top-3 Reranked Results:")
    for idx, (orig_idx, score, text) in enumerate(ranked):
        print(f"  {idx+1}. [{orig_idx}] score={score:.3f}: {text}")


# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 7: TOOLS
# ════════════════════════════════════════════════════════════════════════════

TOOLS_TUTORIAL = """
Learn how to use tools and create custom ones

✓ What you'll learn:
  - Use built-in tools
  - Execute tools by name
  - Create custom tools
  - Register tools

Code Examples:
"""

def tutorial_tools():
    """Tutorial on tools"""
    from apps.tools.registry import default_registry
    import asyncio
    
    async def main():
        registry = default_registry
        
        # Example 1: List available tools
        tools = registry.list_tools()
        print("Available tools:")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")
        
        # Example 2: Execute a tool
        result = await registry.execute_tool(
            "calculator",
            expression="10 * 5 + 3"
        )
        print(f"\nCalculator result: {result}")
        
        # Example 3: Create custom tool
        from apps.tools.registry import Tool
        
        class GreeterTool(Tool):
            @property
            def name(self):
                return "greeter"
            
            @property
            def description(self):
                return "Greets people by name"
            
            async def execute(self, name: str = "User", **kwargs):
                return f"Hello, {name}!"
        
        # Register and use
        # registry.register(GreeterTool())
        # result = await registry.execute_tool("greeter", name="Alice")
        # print(f"Greeter result: {result}")
    
    # asyncio.run(main())


# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 8: KNOWLEDGE GRAPH
# ════════════════════════════════════════════════════════════════════════════

KNOWLEDGE_GRAPH_TUTORIAL = """
Learn how to build semantic knowledge graphs

✓ What you'll learn:
  - Add entities
  - Create relationships
  - Query the graph
  - Find paths between entities

Code Examples:
"""

def tutorial_knowledge_graph():
    """Tutorial on knowledge graph"""
    from apps.knowledge.graph import SimpleKnowledgeGraph
    
    kg = SimpleKnowledgeGraph()
    
    # Example 1: Add entities
    ai = kg.add_entity("ai", "Artificial Intelligence", "Field", {"founded": 1956})
    ml = kg.add_entity("ml", "Machine Learning", "Subfield")
    dl = kg.add_entity("dl", "Deep Learning", "Subfield")
    nn = kg.add_entity("nn", "Neural Networks", "Technique")
    
    print("Entities created:")
    print(f"  {ai}")
    print(f"  {ml}")
    print(f"  {dl}")
    print(f"  {nn}")
    
    # Example 2: Add relationships
    kg.add_relationship("ml", "ai", "is_subset_of")
    kg.add_relationship("dl", "ml", "is_subset_of")
    kg.add_relationship("nn", "dl", "is_used_in")
    kg.add_relationship("ml", "nn", "uses")
    
    print("\nRelationships created")
    
    # Example 3: Query relationships
    related = kg.get_related_entities("ai")
    print(f"\nEntities related to AI:")
    for entity_id, rel_type in related:
        entity = kg.entities[entity_id]
        print(f"  {entity.name} ({rel_type})")
    
    # Example 4: Find paths
    path = kg.find_path("dl", "ai")
    print(f"\nPath from DL to AI: {' -> '.join(path)}")
    
    # Example 5: Export graph
    graph_data = kg.to_dict()
    print(f"\nGraph has {len(graph_data['entities'])} entities and {len(graph_data['relationships'])} relationships")


# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 9: LLM GENERATION
# ════════════════════════════════════════════════════════════════════════════

LLM_GENERATION_TUTORIAL = """
Learn how to generate text with local LLM

✓ What you'll learn:
  - Generate basic responses
  - Use system prompts
  - Control generation parameters
  - Handle streaming output

Code Examples:
"""

def tutorial_llm_generation():
    """Tutorial on LLM generation"""
    from models.llm_router import LLMRouter
    import asyncio
    
    async def main():
        llm = LLMRouter()
        
        # Example 1: Simple generation
        prompt = "What is machine learning?"
        
        response = await llm.generate(
            prompt=prompt,
            system_prompt="You are a helpful AI assistant.",
            temperature=0.7,
            max_tokens=200
        )
        
        print(f"Prompt: {prompt}")
        print(f"Response: {response['content']}")
        
        # Example 2: With context (RAG style)
        context = "Machine learning is a subset of artificial intelligence."
        prompt_with_context = f"""Context: {context}

Question: What is machine learning?
Answer:"""
        
        response = await llm.generate(prompt_with_context)
        print(f"\nResponse with context: {response['content']}")
    
    # asyncio.run(main())


# ════════════════════════════════════════════════════════════════════════════
# TUTORIAL 10: EVALUATION
# ════════════════════════════════════════════════════════════════════════════

EVALUATION_TUTORIAL = """
Learn how to evaluate generated responses

✓ What you'll learn:
  - Detect hallucinations
  - Measure accuracy
  - Compare responses
  - Calculate metrics

Code Examples:
"""

def tutorial_evaluation():
    """Tutorial on evaluation"""
    from eval.hallucination import HallucinationDetector
    from eval.accuracy import AccuracyEvaluator
    
    # Example 1: Hallucination detection
    detector = HallucinationDetector()
    
    context = [
        "Machine learning is a subset of AI",
        "Deep learning uses neural networks"
    ]
    
    response_good = "ML is part of AI and uses statistics"
    response_hallucinated = "ML requires quantum computers"
    
    score_good = detector.detect(response_good, context)
    score_bad = detector.detect(response_hallucinated, context)
    
    print("Hallucination Detection:")
    print(f"  Good response score: {score_good:.3f}")
    print(f"  Hallucinated response score: {score_bad:.3f}")
    
    # Example 2: Accuracy evaluation
    evaluator = AccuracyEvaluator()
    
    reference = "Machine learning is a subset of artificial intelligence"
    generated = "ML is part of artificial intelligence"
    
    score = evaluator.evaluate(generated, reference)
    print(f"\nAccuracy Evaluation:")
    print(f"  Reference: {reference}")
    print(f"  Generated: {generated}")
    print(f"  Similarity score: {score:.3f}")


# ════════════════════════════════════════════════════════════════════════════
# RUN ALL TUTORIALS
# ════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║          COMPONENT TUTORIALS - PRACTICAL EXAMPLES                  ║")
    print("╚════════════════════════════════════════════════════════════════════╝\n")
    
    print("Available tutorials:\n")
    
    print("1. CHUNKING")
    print("-" * 50)
    tutorial_chunking()
    
    print("\n2. EMBEDDINGS")
    print("-" * 50)
    tutorial_embeddings()
    
    print("\n3. RERANKING")
    print("-" * 50)
    tutorial_reranking()
    
    print("\n4. TOOLS")
    print("-" * 50)
    tutorial_tools()
    
    print("\n5. KNOWLEDGE GRAPH")
    print("-" * 50)
    tutorial_knowledge_graph()
    
    print("\n6. EVALUATION")
    print("-" * 50)
    tutorial_evaluation()
    
    print("\n" + "=" * 70)
    print("Uncomment asyncio.run() calls to run async tutorials:")
    print("  - tutorial_ingestion()")
    print("  - tutorial_vector_store()")
    print("  - tutorial_rag()")
    print("  - tutorial_llm_generation()")
