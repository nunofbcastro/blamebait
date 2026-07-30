from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from github_profile import GitHubError, fetch_github_dossier
from intensities import INTENSITIES_BY_ID, list_intensities_public
from roast import friendly_model_error, generate_roast, is_safety_block
from styles import STYLES_BY_ID, list_styles_public

# .env na raiz do projeto (ou em backend/)
_root = Path(__file__).resolve().parent.parent
load_dotenv(_root / ".env")
load_dotenv()

app = FastAPI(
    title="Blamebait API",
    description="Rage bait a partir de contas GitHub - repos, commits, vanity metrics.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RoastRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=39, description="Username GitHub")
    style: str = Field(default="twitter", description="ID do estilo de rage bait")
    intensity: str = Field(default="spicy", description="mild | spicy | nuclear")
    lang: str = Field(default="pt", description="pt | en | es | fr")


class HealthResponse(BaseModel):
    status: str
    service: str
    styles: int
    intensities: int


@app.get("/api/health", response_model=HealthResponse)
def health():
    return {
        "status": "ok",
        "service": "blamebait",
        "styles": len(STYLES_BY_ID),
        "intensities": len(INTENSITIES_BY_ID),
    }


@app.get("/api/styles")
def get_styles():
    return {"styles": list_styles_public()}


@app.get("/api/intensities")
def get_intensities():
    return {"intensities": list_intensities_public()}


@app.get("/api/profile/{username}")
def get_profile(username: str):
    try:
        dossier = fetch_github_dossier(username)
    except GitHubError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    return {
        "username": dossier["username"],
        "name": dossier.get("name"),
        "bio": dossier.get("bio"),
        "avatar_url": dossier.get("avatar_url"),
        "profile_url": dossier.get("profile_url"),
        "public_repos": dossier.get("public_repos"),
        "followers": dossier.get("followers"),
        "following": dossier.get("following"),
        "total_stars": dossier.get("total_stars"),
        "account_age_years": dossier.get("account_age_years"),
        "top_languages": dossier.get("top_languages"),
        "top_repos": dossier.get("top_repos")[:5],
        "roast_hooks": dossier.get("roast_hooks"),
        "recent_activity": dossier.get("recent_activity"),
    }


@app.post("/api/roast")
def roast(req: RoastRequest):
    username = req.username.strip().lstrip("@")
    if not username:
        raise HTTPException(status_code=400, detail="Username vazio.")

    if req.style not in STYLES_BY_ID:
        raise HTTPException(
            status_code=400,
            detail=f"Estilo desconhecido: {req.style}. Usa GET /api/styles.",
        )
    if req.intensity not in INTENSITIES_BY_ID:
        raise HTTPException(
            status_code=400,
            detail=f"Intensidade desconhecida: {req.intensity}. Usa GET /api/intensities.",
        )

    try:
        return generate_roast(username, req.style, req.intensity, req.lang)
    except GitHubError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    except Exception as exc:
        detail = friendly_model_error(exc)
        status = 422 if is_safety_block(str(exc)) else 502
        raise HTTPException(status_code=status, detail=detail) from exc


@app.get("/")
def root():
    return {
        "name": "Blamebait",
        "tagline": "Git blame, but for engagement.",
        "docs": "/docs",
    }
