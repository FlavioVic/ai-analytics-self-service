# GameStore BI

> Self-service analytics platform for a digital game store.
> Type a question in Portuguese → AI converts it to SQL → results are returned instantly.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-latest-009688?style=flat-square&logo=fastapi&logoColor=white)
![Angular](https://img.shields.io/badge/Angular-18-DD0031?style=flat-square&logo=angular&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?style=flat-square&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-AI-4285F4?style=flat-square&logo=google&logoColor=white)
![CI](https://github.com/FlavioVic/ai-analytics-self-service/actions/workflows/ci.yml/badge.svg)

---

## What it does

GameStore BI lets business users query a game store database using plain Portuguese — no SQL knowledge required.

- **Natural Language → SQL**: The user types *"Top 10 games by revenue this month"* and the app uses Google Gemini to generate and execute the correct SQL.
- **Customer Segmentation**: An RFM-based KMeans pipeline automatically classifies customers as VIP, Fiel, Casual, or Inativo.
- **Steam Sync**: Optionally import the real Steam game catalog via the Steam API.

---

## Architecture

The backend follows **Clean (Hexagonal) Architecture**. The core business logic depends only on abstractions (ports); all I/O is handled by swappable adapters.

```
┌──────────────────────────────────────────────────────────┐
│  Frontend — Angular 18 (SPA)                             │
│  Query interface · Results (table / JSON / SQL) · History │
└────────────────────────┬─────────────────────────────────┘
                         │ HTTP / REST
┌────────────────────────▼─────────────────────────────────┐
│  API — FastAPI                                            │
│  /api/v1/query  /api/v1/segments  /api/v1/sync  /health  │
│  CORS · request logging · SQL safety validator            │
└────────────────────────┬─────────────────────────────────┘
                         │
┌────────────────────────▼─────────────────────────────────┐
│  Application — Use Cases                                  │
│  NaturalLanguageQueryUseCase · run_segmentation           │
└──────┬──────────────────────────────────┬────────────────┘
       │ NLToSQLPort                       │ QueryExecutorPort
       │ SchemaInspectorPort               │
┌──────▼──────────────────┐  ┌────────────▼───────────────┐
│  Infrastructure          │  │  Services                  │
│  GeminiAdapter (NL→SQL) │  │  feature_engineering       │
│  SQLAlchemySchemaInspector│  │  (RFM via SQL aggregation) │
│  SQLAlchemyQueryExecutor │  │  segmentation (KMeans)     │
│  SteamClient             │  │  steam_sync                │
└──────────────────────────┘  └────────────────────────────┘
                         │
┌────────────────────────▼─────────────────────────────────┐
│  PostgreSQL 15                                            │
│  products · orders · order_items · customers              │
│  customer_segments · categories · platforms               │
└──────────────────────────────────────────────────────────┘
```

### Key design decisions

| Decision | Why |
|---|---|
| Ports & Adapters | `NLToSQLPort` decouples the use case from Gemini — swap to any LLM without touching business logic |
| Schema discovery at runtime | `SQLAlchemySchemaInspector` introspects the live DB and injects DDL into the prompt — no hardcoded schema |
| SQL safety validator | Strips comments, blocks multi-statements, dangerous server functions, `SELECT … INTO` and row locks; allows only `SELECT`/`WITH` |
| Read-only execution | AI-generated SQL runs in a `READ ONLY` transaction under a role with `SELECT` only (`SQL_READONLY_ROLE`), with a statement timeout and a row cap, so even a query that slips past the validator cannot write or read server files |
| RFM via single SQL | Aggregation done in the DB (not in-memory with pandas) — scales to millions of orders |
| Segmentation atomicity | All cluster upserts run in a single transaction with rollback on error |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, FastAPI, SQLAlchemy, Pydantic v2 |
| AI | Google Gemini (`google-genai` SDK) |
| Data Science | scikit-learn (KMeans), pandas, numpy |
| Database | PostgreSQL 15 |
| Frontend | Angular 18 (standalone components), SCSS |
| Infrastructure | Docker, Docker Compose, Nginx |
| Quality | ruff, black, isort, pytest, pre-commit |
| CI | GitHub Actions |

---

## Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- A [Google Gemini API key](https://aistudio.google.com/app/apikey) (free tier works)

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env and fill in GOOGLE_API_KEY (required) and POSTGRES_* values
```

### 2. Start the stack

```bash
docker compose up --build -d
```

### 3. Seed the database

```bash
docker compose exec api python scripts/seed_database.py
```

> Or use `bash run.sh` which does steps 2 and 3 automatically (Linux/WSL).

### 4. Open the app

| Service | URL |
|---|---|
| Frontend | http://localhost:4200 |
| API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |

---

## API Endpoints

### Natural Language Query

```http
POST /api/v1/query/
Content-Type: application/json

{ "natural_language_query": "Top 10 games by revenue this month" }
```

Response:
```json
{
  "natural_language_query": "Top 10 games by revenue this month",
  "interpretation": "Ranking the 10 best-selling games by net revenue in the current month...",
  "sql_query": "SELECT p.name AS product_name, SUM(...) AS total_revenue FROM ...",
  "results": {
    "columns": ["product_name", "total_revenue"],
    "rows": [["Elden Ring", 45230.50], ["..."]],
    "row_count": 10
  }
}
```

### Customer Segmentation

```http
POST /api/v1/segments/run?num_segments=4   # triggers background job
GET  /api/v1/segments/                     # list all segments
GET  /api/v1/segments/{id}                 # get segment details
```

### Steam Sync

```http
POST /api/v1/sync/steam?limit=1000   # import games from Steam catalog
```

---

## Project Structure

```
├── app/
│   ├── api/                    # FastAPI routes
│   ├── application/
│   │   └── use_cases/          # Orchestration (NL query, segmentation)
│   ├── core/                   # Config, database, logger
│   ├── domain/
│   │   ├── entities/           # Pure domain objects (QueryResult)
│   │   ├── exceptions.py       # Domain exceptions
│   │   └── ports/              # Abstractions (NLToSQLPort, QueryExecutorPort, SchemaInspectorPort)
│   ├── infrastructure/
│   │   ├── ai/                 # GeminiAdapter
│   │   └── db/                 # SQLAlchemyQueryExecutor, SQLAlchemySchemaInspector
│   ├── models/                 # SQLAlchemy ORM models
│   ├── schemas/                # Pydantic request/response schemas
│   ├── security/               # SQL safety validator
│   └── services/               # RFM feature engineering, KMeans segmentation, Steam sync
├── frontend/                   # Angular 18 SPA
│   └── src/app/
│       ├── core/               # ApiService
│       └── features/query/     # Query component
├── tests/                      # pytest (unit + integration)
├── scripts/
│   └── seed_database.py        # Populates DB with realistic demo data
├── .env.example                # Environment variable template
├── docker-compose.yml          # Full stack (db + api + frontend)
├── docker-compose.backend.yml  # Backend only (db + api)
├── docker-compose.frontend.yml # Frontend only (points to remote API)
├── Dockerfile                  # API image
├── Makefile                    # lint, format, test, docker-up/down
└── pyproject.toml              # ruff, black, isort, pytest config
```

---

## Running Tests

```bash
# Inside Docker
docker compose exec api pytest

# Locally (requires a running PostgreSQL)
cp .env.example .env   # configure POSTGRES_* to point to your local DB
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

---

## Deploying backend and frontend separately

**Backend only:**
```bash
docker compose -f docker-compose.backend.yml up --build -d
# API available at http://localhost:8000
```

**Frontend only** (pointing to a remote API):
```bash
export BACKEND_URL=https://api.yourhost.com
docker compose -f docker-compose.frontend.yml up --build -d
```

---

## Steam Integration (optional)

Import the real Steam game catalog (100k+ games):

```bash
curl -X POST "http://localhost:8000/api/v1/sync/steam?limit=2000"
```

Requires `STEAM_API_KEY` in your `.env`. Games are imported with `price=0` and category "Outros" (the Steam API does not return genres in bulk).

---

*Portfolio project — self-service BI for a digital game store.*
