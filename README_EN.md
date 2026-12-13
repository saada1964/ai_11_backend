# Dynamic AI Agent Kernel

<p>
  <a href="README.md"><b>العربية</b></a> |
  <a href="README_EN.md"><b>English</b></a>
</p>

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)
![Redis](https://img.shields.io/badge/Redis-7+-red.svg)
![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)

A modular, production-oriented AI agent platform for multi-user environments, dynamic model orchestration, and advanced workflow automation.

The system is built with FastAPI, PostgreSQL, Redis, Celery, and Docker. It provides a flexible architecture for integrating language models, tools, memory systems, and execution strategies.

## Key Features

- Dynamic LLM management with database-backed model configuration
- Dynamic tool registry and runtime tool selection
- Multi-layer memory with short-term, medium-term, and long-term storage
- Semantic memory retrieval using vector embeddings and pgvector
- Planning and execution pipeline with Planner, Executor, and Orchestrator components
- Hierarchical tools that support specialized sub-agents
- Self-evaluation and self-correction mechanisms
- Real-time streaming responses
- Cost tracking and accounting for models and tools
- Distributed tracing, metrics, and observability with OpenTelemetry
- REST API with automatic OpenAPI documentation
- Docker-ready deployment

## Architecture

The platform uses a layered architecture centered around an Orchestrator that manages the complete request lifecycle.

- **Orchestrator**: Coordinates end-to-end execution.
- **Planner**: Converts natural-language requests into executable plans.
- **Executor**: Executes tasks and manages dependencies.
- **Memory System**: Provides semantic retrieval and contextual augmentation.
- **Tool Framework**: Supports traditional and hierarchical tools.
- **Accounting System**: Tracks usage and costs.
- **Observability Layer**: Captures metrics, traces, and error data.

## Technology Stack

- FastAPI and Python 3.11+
- PostgreSQL with pgvector
- Redis caching and message brokering
- Celery background processing
- Docker and Docker Compose
- OpenTelemetry observability
- Async-first architecture

## Advanced Capabilities

### Self-Correction

- Independent plan critique and quality evaluation
- Automatic plan improvement with quality scoring
- Circular dependency and plan validation
- Real-time execution quality monitoring

### Dynamic Memory

- Vector-based semantic retrieval
- Automatic integration of relevant memories into plans
- Advanced embedding generation
- Memory usage pattern analysis
- Relevance scoring for the current request

### Hierarchical Tools

- Specialized sub-agents for research, web analysis, and data processing
- Complex tools backed by sub-agents
- Multi-agent coordination
- Automatic tool selection
- Complex task decomposition

### Interactive UI Components

- Text, code, alert, table, chart, map, image, and form components
- Automatic conversion of data into suitable UI components
- Dynamic component management and tracking

### Observability

- Distributed tracing across system components
- OpenTelemetry integration
- Real-time metrics and performance monitoring
- Error tracking with detailed context
- System health and analytics dashboards

## Project Structure

```text
ai_agent_kernel/
├── api/                    # FastAPI endpoints
├── config/                 # Application configuration
├── core/                   # Core components
│   ├── llm_client.py       # Dynamic model system
│   ├── tools.py            # Tool system
│   ├── planner.py          # Intelligent planner
│   ├── executor.py         # Task executor
│   ├── accounting.py       # Accounting system
│   └── orchestrator.py     # Main orchestrator
├── database/               # Database configuration
├── models/                 # SQLAlchemy models
├── schemas/                # Pydantic models
├── workers/                # Celery tasks
├── main.py                 # Main entry point
├── requirements.txt        # Python dependencies
├── Dockerfile
└── docker-compose.yml
```

## Quick Start

### Requirements

- Docker and Docker Compose
- Python 3.11+
- Git

### 1. Clone the project

```bash
git clone https://github.com/saada1964/ai_11_backend.git
cd ai_11_backend
```

### 2. Configure environment variables

```bash
cp .env.example .env
# Edit .env and add your API keys.
```

### 3. Start the services

```bash
docker-compose up -d
```

### 4. Run the application

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Run a worker (optional)

```bash
celery -A workers.celery worker --loglevel=info
```

## API Documentation

After the application starts, open:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health check: http://localhost:8000/health

## Core API Endpoints

### Invoke the main agent

```bash
curl -X POST "http://localhost:8000/agent/invoke" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is artificial intelligence?",
    "user_id": 1
  }'
```

### Invoke streaming mode

```bash
curl -X POST "http://localhost:8000/agent/invoke-stream" \
  -H "Content-Type: application/json" \
  -N \
  -d '{
    "query": "Explain machine learning in detail",
    "user_id": 1
  }'
```

### Manage models

```bash
# List models
curl "http://localhost:8000/models/active"

# Create a model
curl -X POST "http://localhost:8000/models/" \
  -H "Content-Type: application/json" \
  -d '{"name": "GPT-4", "provider": "openai"}'
```

### Manage tools

```bash
# List tools
curl "http://localhost:8000/tools/"

# Test a tool
curl -X POST "http://localhost:8000/tools/test" \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "web_search", "parameters": {"query": "AI"}}'
```

### Conversations

```bash
# List a user's conversations
curl "http://localhost:8000/conversations/user/1"

# List conversation messages
curl "http://localhost:8000/conversations/1/messages"
```

## Core Components

### Orchestrator

Manages the complete request lifecycle:

- Retrieves memory and context
- Builds an execution plan
- Executes the plan
- Builds the final response

### Planner

Converts natural-language requests into plans:

- Analyzes user intent
- Builds dependency graphs
- Identifies required tools

### Executor

Executes plan steps:

- Manages dependencies
- Runs synchronous and asynchronous tools
- Aggregates results

### Tool System

Traditional tools include:

- `web_search_serper`: Fast web search
- `wikipedia_search`: Wikipedia search
- `advanced_calculator`: Safe calculation
- `search_user_documents`: Document search

Hierarchical tools include:

- `research_workflow`: End-to-end research workflows
- `web_analysis`: Advanced web content analysis
- `data_processing`: Data processing and analysis
- `complex_executor`: Multi-step task execution

### Accounting

- Calculates the cost of each request
- Manages user balances
- Tracks usage
- Produces detailed reports

## Usage Examples

### Simple request

```bash
curl -X POST "http://localhost:8000/agent/invoke" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is artificial intelligence?",
    "user_id": 1
  }'
```

### Complex request

```bash
curl -X POST "http://localhost:8000/agent/invoke" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Find the latest AI developments, then calculate 25 * 4",
    "user_id": 1
  }'
```

## Testing

```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Run coverage
pytest tests/ --cov=ai_agent_kernel --cov-report=html
```

```bash
# Health checks
curl http://localhost:8000/health
curl http://localhost:8000/health/detailed

# Models and tools
curl "http://localhost:8000/models/"
curl "http://localhost:8000/tools/"
```

Run the specialized system test suites:

```bash
python test_system.py
python test_self_correction.py
python test_dynamic_memory.py
python test_hierarchical_tools.py
python test_ui_components.py
```

## Production Deployment

```bash
docker build -t ai-agent-kernel:latest .
docker-compose --profile production up -d
```

Example production environment variables:

```bash
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql+asyncpg://user:pass@postgres:5432/ai_agent_kernel
```

## Contributing

1. Fork the project.
2. Create a feature branch.
3. Commit the changes.
4. Push the branch.
5. Open a pull request.

## License

MIT License. See the LICENSE file for details.

## Support

- API documentation: http://localhost:8000/docs
- Issues: https://github.com/saada1964/ai_11_backend/issues
