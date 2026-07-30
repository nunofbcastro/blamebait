# Blamebait

**Git blame, but for engagement.**

Passa um username GitHub. O Blamebait analisa repos, frequência de commits, linguagens, stars e sinais de abandono, e gera rage bait sob medida.

![Blamebait](./blamebait-logo.png)

---

## Stack

| Camada | Tech |
|--------|------|
| API | FastAPI + LangChain + GitHub API |
| UI | React + Vite + TypeScript |
| Deploy | Docker Compose |

## Estilos

X/Twitter dunk · LinkedIn passivo-agressivo · Reddit roast · Hacker News snark · Discord callout · Obituário de carreira

## Intensidades

Suave · Picante · Nuclear

## Arranque local

### 1. Ambiente

```bash
cp .env.example .env
# edita LLM_API_KEY / LLM_BASE_URL / LLM_MODEL
# opcional: GITHUB_TOKEN (recomendado)
```

### 2. API

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Docs: http://localhost:8000/docs

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

UI: http://localhost:5173 (proxy `/api` → `:8000`)

## Docker

```bash
cp .env.example .env
docker compose up --build
```

- **Site:** http://localhost:3000  
- **API:** http://localhost:8000/docs  

## API

```http
GET  /api/health
GET  /api/styles
GET  /api/intensities
GET  /api/profile/{username}
POST /api/roast
Content-Type: application/json

{ "username": "octocat", "style": "twitter", "intensity": "spicy", "lang": "pt" }
```

## Estrutura

```
backend/     FastAPI + GitHub dossier + LLM roast
frontend/    React (Blamebait UI)
```
