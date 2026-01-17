#!/usr/bin/env python3
"""
Step-by-Step Component Reference
What each component does in the end-to-end flow
"""

COMPONENTS_GUIDE = """
================================================================================
COMPONENT REFERENCE: END-TO-END FLOW BREAKDOWN
================================================================================

================================================================================
STEP 1: INGESTION - Get Data From Multiple Sources
================================================================================

Component: ingestion.news.NewsIngester
Location: ingestion/news.py
Purpose: Fetch and ingest news articles and content

What it does:
  - Connects to news APIs (NewsAPI, RSS feeds, etc.)
  - Fetches articles matching criteria
  - Normalizes data into standard format
  - Adds metadata (source, timestamp, author)

Input:
  - sources: List[str] - Data sources to ingest from
  - filters: Optional filters (date range, keywords)

Output:
  - documents: List[Dict] with:
    - title: str
    - content: str
    - source: str
    - timestamp: str
    - url: str
    - metadata: dict

Also Available:
  - ingestion.stocks.StockIngester - Financial data
  - ingestion.ecommerce.EcommerceIngester - Product data
  - ingestion.google_trends.TrendsIngester - Trend data


================================================================================
STEP 2A: CHUNKING - Split Documents Into Manageable Pieces
================================================================================

Component: apps.rag.retriever.SimpleChunker
Location: apps/rag/retriever.py
Purpose: Break large documents into smaller chunks for embedding

What it does:
  • Splits text intelligently (by sentences, lines, or tokens)
  • Maintains context and metadata
  • Creates overlap between chunks (sliding window)
  • Preserves document structure

Chunking Strategies:

1. Sentence-based (default):
   Example: "This is sentence one. This is sentence two."
   With chunk_size=1:
     - Chunk 1: "This is sentence one."
     - Chunk 2: "This is sentence two."

2. Line-based:
   Example: "Line 1\nLine 2\nLine 3"
   With lines_per_chunk=2:
     - Chunk 1: "Line 1\nLine 2"
     - Chunk 2: "Line 3"

Code Example:
  chunker = SimpleChunker()
  chunks = chunker.chunk_by_sentences(text, chunk_size=3)
  # Each chunk is ~3 sentences

Why Chunking?
  • Embeddings have max token limits (~512 tokens typically)
  • Smaller chunks are more specific and retrievable
  • Improves semantic relevance in searches


═══════════════════════════════════════════════════════════════════════════════
STEP 2B: EMBEDDING - Convert Text To Vectors
═══════════════════════════════════════════════════════════════════════════════

Component: models.embeddings.EmbeddingModel
Location: models/embeddings.py
Purpose: Convert text chunks into 384-dimensional vectors

What it does:
  • Uses all-MiniLM-L6-v2 model (sentence-transformers)
  • Encodes semantic meaning into vectors
  • Normalizes embeddings for cosine similarity
  • Supports batch encoding

Model: all-MiniLM-L6-v2
  • 22MB model size (lightweight)
  • 384-dimensional output
  • Trained on semantic similarity tasks
  • ~50ms per chunk

Code Example:
  embedding_model = EmbeddingModel()
  
  # Single embedding
  emb = embedding_model.encode("Hello world")
  # Returns: numpy array of shape (384,)
  
  # Batch embeddings
  embs = embedding_model.encode(["text1", "text2", "text3"])
  # Returns: numpy array of shape (3, 384)

Why Embeddings?
  • Captures semantic meaning (not just keywords)
  • Enables similarity search (cosine distance)
  • Dimensionality reduction (from tokens to 384 dims)
  • Fast retrieval with vector indexing


═══════════════════════════════════════════════════════════════════════════════
STEP 3: MEMORY STORAGE - Index and Store For Fast Retrieval
═══════════════════════════════════════════════════════════════════════════════

Component A: memory.vector.store.VectorStore
Location: memory/vector/store.py
Purpose: Store embeddings for semantic search

What it does:
  • Maintains index of embeddings
  • Supports similarity search
  • Filters by metadata
  • Handles approximate nearest neighbor search

Interface:
  await vector_store.add(embedding, text, metadata)
  results = await vector_store.search(query_embedding, top_k=5)
  await vector_store.delete(doc_id)


Component B: memory.graph.store.GraphStore
Location: memory/graph/store.py
Purpose: Store semantic relationships between entities

What it does:
  • Uses Neo4j for persistent graph storage
  • Stores entities and relationships
  • Supports Cypher queries
  • Enables relationship reasoning

Interface:
  graph_store.add_node({"name": "AI", "type": "Topic"})
  graph_store.add_relationship("AI", "ML", "includes")
  results = graph_store.query("MATCH (n:Topic) RETURN n")


Component C: apps.knowledge.graph.SimpleKnowledgeGraph
Location: apps/knowledge/graph.py
Purpose: In-memory semantic graph (lightweight version of Neo4j)

What it does:
  • Stores entities (objects with properties)
  • Stores relationships (connections between entities)
  • Path finding (BFS to find connections)
  • Query by relationship type
  • Export to JSON/dict

Code Example:
  kg = SimpleKnowledgeGraph()
  
  # Add entities
  ai = kg.add_entity("ai", "Artificial Intelligence", "Field")
  ml = kg.add_entity("ml", "Machine Learning", "Subfield")
  
  # Add relationship
  kg.add_relationship("ml", "ai", "is_subset_of")
  
  # Query
  related = kg.get_related_entities("ai")
  path = kg.find_path("ml", "ai")


═══════════════════════════════════════════════════════════════════════════════
STEP 4: RAG RETRIEVAL - Find Relevant Documents
═══════════════════════════════════════════════════════════════════════════════

Component: apps.rag.retriever.RAGRetriever
Location: apps/rag/retriever.py
Purpose: Retrieve relevant context for a query

What it does:
  1. Embeds the user query
  2. Searches vector store for similar embeddings
  3. Returns top-k matching documents
  4. Preserves metadata and source information

Code Example:
  rag = RAGRetriever()
  
  # Add documents
  await rag.add_document("Machine learning is a subset of AI")
  
  # Retrieve
  query = "What is machine learning?"
  results = await rag.retrieve(query, top_k=5)
  # Returns: [{"text": "...", "score": 0.85}, ...]

How it works:
  1. Query Embedding:
     "What is ML?" → [0.2, 0.5, ..., 0.1] (384 dims)
  
  2. Vector Search:
     Find embeddings most similar to query embedding
     Using cosine similarity
  
  3. Return Top-K:
     Top 5 most similar documents with scores

Why RAG?
  • Provides current/specific information
  • Reduces hallucination
  • Grounds responses in facts
  • Enables knowledge cutoff bypass


═══════════════════════════════════════════════════════════════════════════════
STEP 5: RERANKING - Sort Results By Relevance
═══════════════════════════════════════════════════════════════════════════════

Component: models.reranker.RerankerModel
Location: models/reranker.py
Purpose: Score and reorder search results for relevance

What it does:
  • Uses cross-encoder model (BAAI/bge-reranker-small)
  • Computes relevance score for each (query, document) pair
  • More accurate than embedding similarity
  • Orders results by relevance score

Model: BAAI/bge-reranker-small
  • 137MB model size
  • Trained specifically for ranking
  • Scores 0-1 (higher = more relevant)
  • ~200ms for top-50 documents

Code Example:
  reranker = RerankerModel()
  
  query = "What is machine learning?"
  docs = ["Document 1", "Document 2", "Document 3"]
  
  ranked = reranker.rerank(query, docs, top_k=2)
  # Returns: [(0, 0.92, "Document 1"), (2, 0.78, "Document 3")]

Why Reranking?
  • Embedding similarity ≠ true relevance
  • Cross-encoders model query-doc interaction
  • Improves top-k precision
  • Only scores top candidates (efficient)

Typical Flow:
  1. BM25 (keyword search) → 1000 candidates
  2. Embedding similarity → 100 candidates
  3. Reranking → 10 final results


═══════════════════════════════════════════════════════════════════════════════
STEP 6: TOOL USAGE - Execute External Functions
═══════════════════════════════════════════════════════════════════════════════

Component: apps.tools.registry.ToolRegistry
Location: apps/tools/registry.py
Purpose: Provide agents with external capabilities

Available Tools:

1. CalculatorTool
   - Evaluates math expressions
   - Safe eval with restricted namespace
   - Example: "2 + 2 * 3" → 8

2. WebSearchTool
   - Searches the web
   - Fetchs current information
   - Mock implementation (integrate with real APIs)

3. CodeExecutionTool
   - Runs Python code safely
   - Restricted namespace (only safe builtins)
   - Example: "sum([1, 2, 3])" → 6

Code Example:
  registry = default_registry
  
  # List tools
  tools = registry.list_tools()
  
  # Execute tool
  result = await registry.execute_tool(
    "calculator",
    expression="10 * 5 + 3"
  )
  # Returns: "Result: 53"
  
  # Add custom tool
  class CustomTool(Tool):
    @property
    def name(self):
      return "my_tool"
    
    async def execute(self, **kwargs):
      # Your implementation
      return result
  
  registry.register(CustomTool())

When Tools Are Used:
  • Query asks for calculation
  • Query needs current data
  • Query asks for code execution
  • Query requires external APIs


═══════════════════════════════════════════════════════════════════════════════
STEP 7: RESPONSE GENERATION - Generate Answer With LLM
═══════════════════════════════════════════════════════════════════════════════

Component: models.llm_router.LLMRouter
Location: models/llm_router.py
Purpose: Generate text responses using local LLM

What it does:
  • Formats context + query as prompt
  • Sends to Ollama (local LLM server)
  • Generates response token-by-token
  • Respects temperature and token limits

LLM: Qwen 7B (via Ollama)
  • 4.4GB model size
  • 7 billion parameters
  • ~2 seconds per 500 tokens
  • Runs locally on CPU/GPU

Code Example:
  llm_router = LLMRouter()
  
  prompt = '''Context: Machine learning is AI.
  
  Question: What is ML?
  
  Answer:'''
  
  response = await llm_router.generate(
    prompt,
    system_prompt="You are helpful.",
    temperature=0.7,
    max_tokens=500
  )
  # Returns: {
  #   "content": "Machine learning...",
  #   "provider": "ollama",
  #   "model": "qwen:7b"
  # }

Prompt Engineering:
  • System prompt: Sets behavior/tone
  • Context: Retrieved documents
  • Question: User query
  • Answer: Generation target

Temperature:
  • 0.0 = Deterministic (same every time)
  • 0.7 = Balanced (default)
  • 1.0+ = Creative/random


═══════════════════════════════════════════════════════════════════════════════
STEP 8: EVALUATION - Check Response Quality
═══════════════════════════════════════════════════════════════════════════════

Component A: eval.hallucination.HallucinationDetector
Location: eval/hallucination.py
Purpose: Detect false or fabricated information

What it does:
  • Checks if response contradicts context
  • Identifies unsupported claims
  • Flags speculative statements
  • Returns hallucination score (0-1)

Code Example:
  detector = HallucinationDetector()
  
  context = ["AI is intelligent", "ML is a subset of AI"]
  response = "AI can think like humans"
  
  score = detector.detect(response, context)
  # Returns: 0.7 (high hallucination)


Component B: eval.accuracy.AccuracyEvaluator
Location: eval/accuracy.py
Purpose: Compare generated response to reference answer

What it does:
  • Computes similarity between generated and reference
  • Uses BLEU/ROUGE scores
  • Checks factual correctness
  • Returns accuracy metrics

Code Example:
  evaluator = AccuracyEvaluator()
  
  reference = "Machine learning is a subset of AI"
  generated = "ML is part of artificial intelligence"
  
  score = evaluator.evaluate(generated, reference)
  # Returns: ~0.85 (high similarity)


Component C: eval.cost.CostTracker
Location: eval/cost.py
Purpose: Track resource usage and costs

What it does:
  • Counts tokens used
  • Estimates costs
  • Tracks per-component usage
  • Compiles reports

Metrics Tracked:
  • Input tokens
  • Output tokens
  • Model used
  • Timestamp
  • Duration


═══════════════════════════════════════════════════════════════════════════════
ORCHESTRATION: END-TO-END PIPELINE
═══════════════════════════════════════════════════════════════════════════════

Component: end_to_end_flow.EndToEndPipeline
Location: end_to_end_flow.py
Purpose: Orchestrate all components into a coherent workflow

Main Methods:

1. ingest_data(sources) → documents
   - Calls ingestion module
   - Returns raw documents

2. chunk_and_embed(documents) → chunked_docs
   - Uses SimpleChunker
   - Applies EmbeddingModel

3. store_in_memory(chunked_docs) → void
   - Stores in VectorStore
   - Stores in KnowledgeGraph

4. rag_retrieve(query, top_k) → results
   - Calls RAGRetriever
   - Returns candidates

5. rerank_results(query, results, top_k) → reranked
   - Calls RerankerModel
   - Returns sorted results

6. use_tools(query) → result
   - Checks if tools needed
   - Executes if applicable

7. generate_response(query, context) → response
   - Calls LLMRouter
   - Returns generated text

8. evaluate_response(query, response, context) → scores
   - Calls HallucinationDetector
   - Calls AccuracyEvaluator
   - Returns quality metrics

9. run_complete_flow(query) → final_result
   - Executes all steps in order
   - Logs at each step
   - Returns comprehensive result


═══════════════════════════════════════════════════════════════════════════════
SYSTEM ARCHITECTURE LAYERS
═══════════════════════════════════════════════════════════════════════════════

Layer 1: DATA INGESTION
  └─ ingestion/* (news, stocks, ecommerce, trends)

Layer 2: PROCESSING
  ├─ apps.rag.retriever (chunking)
  ├─ models.embeddings (vectorization)
  └─ models.reranker (ranking)

Layer 3: MEMORY
  ├─ memory.vector.store (embeddings)
  ├─ memory.graph.store (relationships)
  ├─ memory.schemas (data models)
  └─ apps.knowledge.graph (semantic graph)

Layer 4: RETRIEVAL
  ├─ apps.rag.retriever (vector search)
  └─ apps.tools.registry (external tools)

Layer 5: GENERATION
  ├─ models.llm_router (LLM inference)
  └─ apps.agents (multi-agent orchestration)

Layer 6: EVALUATION
  ├─ eval.accuracy (factual correctness)
  ├─ eval.hallucination (false claims)
  ├─ eval.cost (resource tracking)
  └─ apps.evaluator (comprehensive evaluation)

Layer 7: ORCHESTRATION
  └─ end_to_end_flow.EndToEndPipeline


═══════════════════════════════════════════════════════════════════════════════
"""

if __name__ == "__main__":
    print(COMPONENTS_GUIDE)
