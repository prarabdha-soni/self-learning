# Project Structure

```
self-learning-ai/
│
├── apps/
│   ├── __init__.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── main.py              # FastAPI main application
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── planner.py           # Planner Agent
│   │   ├── researcher.py        # Researcher Agent
│   │   └── analyst.py           # Analyst Agent
│   │
│   ├── evaluator/
│   │   ├── __init__.py
│   │   └── core.py              # EvalCore evaluation system
│   │
│   └── ui/
│       ├── __init__.py
│       └── index.html           # Simple web UI
│
├── memory/
│   ├── __init__.py
│   │
│   ├── vector/
│   │   ├── __init__.py
│   │   ├── store.py             # pgvector implementation
│   │   └── init_db.py           # Database initialization
│   │
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── store.py             # Neo4j implementation
│   │   └── init_db.py           # Database initialization
│   │
│   └── schemas/
│       ├── __init__.py
│       └── memory.py            # Memory data schemas
│
├── models/
│   ├── __init__.py
│   ├── llm_router.py            # LLM provider router
│   ├── embeddings.py            # BGE-large embeddings
│   └── reranker.py              # BGE-reranker
│
├── ingestion/
│   ├── __init__.py
│   ├── news.py                  # News ingestion
│   ├── google_trends.py         # Google Trends ingestion
│   ├── stocks.py                # Stock data ingestion
│   └── ecommerce.py            # E-commerce data ingestion
│
├── eval/
│   ├── __init__.py
│   ├── hallucination.py         # Hallucination detection
│   ├── accuracy.py              # Accuracy evaluation
│   └── cost.py                  # Cost tracking
│
├── scheduler/
│   ├── __init__.py
│   └── daily_jobs.py            # Scheduled tasks
│
├── docker-compose.yml           # Docker services configuration
├── Dockerfile                    # Docker image definition
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
├── .gitignore                    # Git ignore rules
├── README.md                     # Project documentation
└── PROJECT_STRUCTURE.md          # This file
```

## Component Overview

### Apps Layer
- **API**: FastAPI REST API with endpoints for querying, agents, memory, and evaluation
- **Agents**: Three specialized agents (Planner, Researcher, Analyst)
- **Evaluator**: Central evaluation system coordinating all evaluation modules
- **UI**: Simple web interface for interacting with the system

### Memory Systems
- **Vector Store**: PostgreSQL with pgvector for semantic search
- **Graph Store**: Neo4j for knowledge graph storage
- **Schemas**: Pydantic models for memory data structures

### Models
- **LLM Router**: Intelligent routing across multiple LLM providers
- **Embeddings**: BGE-large-en-v1.5 for text embeddings
- **Reranker**: BGE-reranker-large for result reranking

### Ingestion
- **News**: RSS feeds and NewsAPI integration
- **Google Trends**: Trending topics and search data
- **Stocks**: Stock market data via yfinance
- **E-commerce**: Product data and market trends

### Evaluation
- **Hallucination**: Detects hallucinations in LLM responses
- **Accuracy**: ROUGE scores, exact match, semantic similarity
- **Cost**: Tracks and analyzes LLM API costs

### Scheduler
- **Daily Jobs**: Automated data ingestion and memory cleanup
