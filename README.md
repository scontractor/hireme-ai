# ApplyAI — Job Application Agent

A production-grade AI agent that tailors your CV and writes a cover letter for every job application — optimised for both ATS systems and human hiring managers.

## What it does

1. **Accepts** a job description (pasted text or URL)
2. **Analyses** the role: hard requirements, ATS keywords, company tone, culture signals
3. **Tailors your CV** from your stored master (LaTeX → PDF) — keywords, reordering, bullet rewrites
4. **Writes a cover letter** matched to the company's voice, values, and the specific role
5. **Logs every application** so you can track and iterate

---

## Architecture

```
┌─────────────────────┐     ┌──────────────────────────────────┐
│   Next.js Frontend  │────▶│        FastAPI Backend           │
│  (React + TypeScript│     │                                  │
│   Tailwind CSS)     │     │  ┌─────────┐  ┌──────────────┐  │
└─────────────────────┘     │  │  Agent  │  │ LaTeX Engine │  │
                             │  │(Claude) │  │  (pdflatex)  │  │
                             │  └────┬────┘  └──────────────┘  │
                             │       │                          │
                             │  ┌────▼──────────────────────┐  │
                             │  │         Tools             │  │
                             │  │ • fetch_job_description   │  │
                             │  │ • google_search           │  │
                             │  │ • compile_latex_to_pdf    │  │
                             │  │ • get/store master CV     │  │
                             │  └───────────────────────────┘  │
                             └──────────────────────────────────┘
                                          │
                             ┌────────────▼────────────┐
                             │   PostgreSQL + S3/MinIO  │
                             │   (applications, PDFs)   │
                             └─────────────────────────┘
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14 (App Router), TypeScript, Tailwind CSS |
| Backend | Python 3.11, FastAPI, async |
| AI Agent | Anthropic Claude (claude-sonnet-4-20250514) with tool use |
| Search | Google Custom Search API |
| LaTeX | TeX Live (pdflatex, via Docker) |
| Database | PostgreSQL (prod) / SQLite (dev) |
| File Storage | MinIO (self-hosted S3-compatible) |
| Infra | Docker Compose, GitHub Actions |

---

## Prerequisites

- Docker & Docker Compose
- Node.js 18+
- Python 3.11+
- An Anthropic API key
- A Google API key + Custom Search Engine ID (for company research)

---

## Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/job-apply-ai.git
cd job-apply-ai
```

### 2. Set environment variables

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Launch with Docker Compose

```bash
docker-compose up --build
```

### 4. Open the app

- Frontend: http://localhost:3000
- Backend API docs: http://localhost:8000/docs
- MinIO console: http://localhost:9001

### 5. Upload your master CV

Go to `http://localhost:3000/cv` and paste your LaTeX source. The system will compile and store it.

---

## Development (without Docker)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

---

## Environment Variables

See `.env.example` for the full list. Key variables:

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Your Anthropic API key |
| `GOOGLE_API_KEY` | **[YOUR GOOGLE API KEY HERE]** |
| `GOOGLE_CSE_ID` | Google Custom Search Engine ID |
| `DATABASE_URL` | PostgreSQL connection string |
| `MINIO_ENDPOINT` | MinIO / S3 endpoint |
| `SECRET_KEY` | JWT signing secret |

---

## Project Structure

```
job-apply-ai/
├── backend/
│   ├── app/
│   │   ├── agent/          # Claude agent + tool definitions
│   │   ├── api/routes/     # FastAPI route handlers
│   │   ├── services/       # LaTeX compiler, job fetcher, storage
│   │   ├── models/         # SQLAlchemy models + Pydantic schemas
│   │   └── core/           # Config, DB, security
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/            # Next.js App Router pages
│   │   ├── components/     # React components
│   │   ├── lib/            # API client, utils
│   │   └── hooks/          # Custom React hooks
│   ├── Dockerfile
│   └── package.json
├── infra/
│   └── .github/workflows/  # CI/CD pipelines
├── scripts/                # DB migrations, seed data
├── docker-compose.yml
└── .env.example
```

---

## Agent Capabilities

The agent runs a 5-step analysis pipeline before producing any output:

1. **Job Decomposition** — extracts hard/soft requirements, ATS keywords, seniority, KPIs
2. **Gap Analysis** — maps candidate experience against requirements; flags gaps
3. **ATS Strategy** — determines keyword placement, section ordering, title alignment
4. **Narrative Strategy** — identifies the strongest transferable proof point
5. **Cover Letter Intelligence** — analyses company tone, values language, recent news

### Quality Gates

Both outputs are checked against internal quality gates before being returned:
- ATS keyword coverage
- No fabricated claims
- Word count compliance (cover letter: 300–400 words)
- LaTeX compilation success
- PDF text-selectability

---

## API Reference

Full interactive docs at `http://localhost:8000/docs` when running.

Key endpoints:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/cv/master` | Retrieve master CV (LaTeX + PDF URL) |
| `PUT` | `/api/cv/master` | Upload/update master CV LaTeX |
| `POST` | `/api/jobs/analyse` | Analyse a job description |
| `POST` | `/api/applications/generate` | Generate tailored CV + cover letter |
| `GET` | `/api/applications` | List all applications |
| `GET` | `/api/applications/{id}` | Get single application + outputs |

---

## Contributing

PRs welcome. Please run tests before submitting:

```bash
# Backend
cd backend && pytest

# Frontend
cd frontend && npm run lint && npm run type-check
```

---

## Licence

MIT
