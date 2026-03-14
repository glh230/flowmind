# 🧠 FlowMind — AI Developer Context Preservation & Resumption

> **Never lose your mental context again.** FlowMind captures your development state and uses AI to bring you back into flow instantly.

[![CI](https://github.com/YOUR_USERNAME/flowmind/workflows/FlowMind%20CI%2FCD/badge.svg)](https://github.com/YOUR_USERNAME/flowmind/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://python.org)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org)

---

## The Problem

Context switching costs developers an average of **23 minutes** to fully recover their mental state after each interruption ([Gloria Mark, UC Irvine](https://ics.uci.edu/)). Over an 8-hour workday, this adds up to **hours of lost productivity**.

Current tools (task managers, notes, IDE sessions) are passive — they don't actively reconstruct your context when you return.

## The Solution

FlowMind **actively captures** your development context — open files, git branch and diff summary, linked issues, terminal history, and your own notes — then uses AI to generate an instant, personalized **"where I left off"** brief every time you resume.

### Key Features

| Feature | Description |
|---------|-------------|
| 🧠 **AI Resumption Briefs** | GPT-4o-mini or local Ollama generates a 3-5 sentence briefing + concrete next steps |
| 📸 **Context Snapshots** | Lightweight auto-captures on git commit, file save, or task switch |
| 📊 **Flow Analytics** | Track focus time, interruptions, and resumption latency over time |
| 🔀 **Git-Aware** | Captures branch, diff summary, and pending commits |
| 🔗 **Issue Linking** | Connect GitHub/Jira issues to your context |
| 🔒 **Privacy-First** | Self-host, works offline with local LLMs via Ollama |

---

## Architecture

```
┌────────────────────────────────────────────────────────┐
│                     FlowMind Stack                     │
├─────────────────┬──────────────────┬──────────────────┤
│   Frontend      │    Backend API   │  Data Layer       │
│   Next.js 14    │   FastAPI 0.111  │  PostgreSQL 16    │
│   React 18      │   Python 3.12    │  Redis (cache)    │
│   TailwindCSS   │   SQLAlchemy     │  SQLAlchemy ORM   │
│   Zustand       │   asyncpg        │  Alembic migrat.  │
│   React Query   │   JWT Auth       │                   │
├─────────────────┴──────────────────┴──────────────────┤
│              AI Layer                                   │
│   OpenAI API (gpt-4o-mini) | Ollama (local LLMs)      │
│   Rule-based fallback (no API key needed)               │
├────────────────────────────────────────────────────────┤
│              Infrastructure                             │
│   Docker + docker-compose | GitHub Actions CI/CD       │
└────────────────────────────────────────────────────────┘
```

### API Routes

```
GET  /health                       Health check
POST /auth/register                Create account
POST /auth/login                   Get JWT token
GET  /auth/me                      Current user

POST /contexts/                    Capture new context
GET  /contexts/                    List all contexts
GET  /contexts/{id}                Get single context
PATCH /contexts/{id}               Update context
DELETE /contexts/{id}              Delete context
POST /contexts/{id}/resume         ⭐ Get AI resumption brief
POST /contexts/{id}/regenerate-brief  Force re-generate brief

POST /snapshots/                   Record auto-snapshot
GET  /snapshots/{context_id}       List snapshots

POST /sessions/start               Start work session
POST /sessions/{id}/end            End session + compute duration
POST /sessions/{id}/interrupt      Record interruption
GET  /sessions/analytics           Flow analytics dashboard
```

---

## Quick Start

### Option A: Docker Compose (Recommended)

```bash
git clone https://github.com/YOUR_USERNAME/flowmind
cd flowmind
cp .env.example .env
# Edit .env — add OPENAI_API_KEY if you have one (optional)
docker compose up -d
```

- **Frontend:** http://localhost:3000
- **API docs:** http://localhost:8000/docs

### Option B: Local Development

#### Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL 16+

#### Backend Setup

```bash
# Create virtualenv
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env — set your DATABASE_URL

# Start API
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
cd src/frontend
npm install

# Set API URL
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

npm run dev
```

---

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://flowmind:flowmind@localhost:5432/flowmind` | Async PostgreSQL URL |
| `SECRET_KEY` | *(must change)* | JWT signing secret |
| `OPENAI_API_KEY` | *(empty)* | OpenAI key; if blank, uses rule-based fallback |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | Compatible with Ollama local server |
| `AI_MODEL` | `gpt-4o-mini` | Change to `llama3` for local Ollama |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | CORS origins |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` (24h) | JWT expiry |

### Using Local Ollama (No API Key)

```bash
# Install and start Ollama
ollama pull llama3
ollama serve

# In .env
OPENAI_BASE_URL=http://localhost:11434/v1
AI_MODEL=llama3
OPENAI_API_KEY=dummy  # Ollama doesn't need a real key
```

---

## Usage Guide

### 1. Capture a Context

Before switching tasks or ending your day:

1. Click **"Capture Context"** in the dashboard
2. Enter the task title, project, branch
3. Paste your open files (one per line)
4. Add a quick note: *"Was debugging the token refresh on line 87, need to check edge case for expired sessions"*
5. Click **"Capture & Generate Brief"** — AI generates your briefing immediately

### 2. Resume a Context

When you return:

1. Click **"Resume"** next to the context
2. Read your personalized briefing (3-5 sentences)
3. Follow the AI-generated next steps
4. Back in flow in under 60 seconds

### 3. Auto-Capture via CLI Agent

```bash
# Coming soon: FlowMind CLI agent for VS Code / terminal
# npm install -g @flowmind/agent
# flowmind capture --auto  # Auto-detects git state, open files
```

---

## Running Tests

```bash
# Backend
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html

# Frontend
cd src/frontend && npm test

# Lint
ruff check src/ tests/
```

---

## Project Structure

```
flowmind/
├── src/
│   ├── api/
│   │   ├── main.py           # FastAPI app entrypoint
│   │   ├── database.py       # Async SQLAlchemy setup
│   │   ├── dependencies.py   # FastAPI DI (auth, db)
│   │   ├── schemas.py        # Pydantic request/response schemas
│   │   ├── security.py       # JWT + bcrypt utilities
│   │   └── routers/          # Route handlers
│   │       ├── auth.py
│   │       ├── contexts.py   # Core context CRUD + resume
│   │       ├── snapshots.py
│   │       ├── sessions.py
│   │       └── health.py
│   ├── models/               # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── context.py
│   │   ├── snapshot.py
│   │   └── work_session.py
│   ├── services/
│   │   └── ai_service.py     # OpenAI + fallback brief generation
│   └── frontend/             # Next.js 14 app
│       ├── app/              # App router
│       ├── components/       # React components
│       ├── store/            # Zustand state
│       └── lib/              # API client
├── tests/
│   ├── api/                  # FastAPI tests
│   └── agents/               # AI service tests
├── docs/
├── .github/workflows/ci.yml  # GitHub Actions CI/CD
├── Dockerfile                # API container
├── Dockerfile.frontend       # Frontend container
├── docker-compose.yml        # Full stack compose
├── requirements.txt          # Python deps
└── pyproject.toml            # Pytest + ruff config
```

---

## Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make changes with tests
4. Run: `ruff check . && pytest`
5. Open a PR

---

## Known Limitations

- **Auto-capture CLI agent** not yet included — context must be captured manually via the web UI or API. A VS Code extension is planned.
- **Alembic migrations** not included in this version — tables are auto-created on startup (suitable for dev/demo). For production, generate migrations with `alembic revision --autogenerate`.
- **No WebSocket support** yet — real-time snapshot streaming planned.
- **Team/org features** (shared contexts, team dashboards) are in the roadmap but not implemented.
- **Peak flow hour** analytics (`peak_flow_hour` field) requires time-series aggregation — currently returns `null`.

---

## License

MIT © 2026 FlowMind Contributors

---

## Versioning

This project follows [Semantic Versioning](https://semver.org/). See [CHANGELOG.md](CHANGELOG.md).

**v1.0.0** — Initial release (2026-03-14)
- Full-stack FastAPI + Next.js implementation
- AI resumption briefs (OpenAI + Ollama + fallback)
- Context CRUD, snapshots, work session tracking
- Flow analytics
- Docker deployment
