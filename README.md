# Self-Learning AI System

A comprehensive self-learning AI system that combines multiple LLM providers, vector and graph memory systems, data ingestion pipelines, and evaluation frameworks.

## Architecture

### Core Components

- **API Layer**: FastAPI-based REST API serving as the main interface
- **AgentFlow**: Multi-agent system with Planner, Researcher, and Analyst agents
- **EvalCore**: Evaluation system for hallucination detection, accuracy measurement, and cost tracking
- **Memory Systems**: Dual memory architecture using pgvector (vector) and Neo4j (graph)
- **Model Router**: Intelligent routing across multiple LLM providers (Qwen, DeepSeek, Llama, OpenAI, Anthropic)
- **Data Ingestion**: Automated pipelines for news, Google Trends, stocks, and e-commerce data
- **Scheduler**: Daily job automation for data collection and processing

## Project Structure

```
self-learning-ai/
├── apps/
│   ├── api/                # FastAPI main application
│   ├── agents/             # AgentFlow agents
│   ├── evaluator/          # EvalCore evaluation system
│   └── ui/                 # Simple web UI
├── memory/
│   ├── vector/             # pgvector implementation
│   ├── graph/              # Neo4j implementation
│   └── schemas/            # Data schemas
├── models/
│   ├── llm_router.py       # LLM provider router
│   ├── embeddings.py       # Embedding models
│   └── reranker.py         # Reranking models
├── ingestion/
│   ├── news.py             # News data ingestion
│   ├── google_trends.py    # Google Trends ingestion
│   ├── stocks.py           # Stock data ingestion
│   └── ecommerce.py        # E-commerce data ingestion
├── eval/
│   ├── hallucination.py    # Hallucination detection
│   ├── accuracy.py         # Accuracy evaluation
│   └── cost.py             # Cost tracking
└── scheduler/
    └── daily_jobs.py       # Scheduled tasks
```

## Setup

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)

### Quick Start

1. Clone the repository and navigate to the project directory

2. Copy environment file:
```bash
cp .env.example .env
```

3. Edit `.env` and add your API keys

4. Start services:
```bash
docker compose up -d
```

5. Initialize databases:
```bash
docker compose exec api python -m memory.vector.init_db
docker compose exec api python -m memory.graph.init_db
```

6. Access the API:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Neo4j Browser: http://localhost:7474

## Usage

### API Endpoints

- `POST /api/v1/query` - Query the AI system
- `POST /api/v1/agents/plan` - Create a plan
- `POST /api/v1/agents/research` - Research a topic
- `POST /api/v1/agents/analyze` - Analyze data
- `GET /api/v1/memory/vector/search` - Vector search
- `GET /api/v1/memory/graph/query` - Graph query
- `POST /api/v1/eval/hallucination` - Evaluate hallucination
- `POST /api/v1/eval/accuracy` - Evaluate accuracy
- `GET /api/v1/eval/cost` - Get cost metrics

### Example Query

```python
import requests

response = requests.post("http://localhost:8000/api/v1/query", json={
    "query": "What are the latest trends in AI?",
    "use_memory": True,
    "agent_type": "researcher"
})
print(response.json())
```

## Development

### Running Locally

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start PostgreSQL and Neo4j:
```bash
docker compose up -d postgres neo4j
```

3. Initialize databases:
```bash
python -m memory.vector.init_db
python -m memory.graph.init_db
```

4. Run the API:
```bash
uvicorn apps.api.main:app --reload
```

### Running Tests

```bash
pytest
```

## Configuration

All configuration is done through environment variables. See `.env.example` for available options.

## License

MIT
