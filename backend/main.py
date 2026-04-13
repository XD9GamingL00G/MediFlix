import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

# Add project root so "backend" is importable when run from backend/ or from root
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from backend.database import init_db
from backend.routers.auth import router as auth_router
from backend.routers.medication import router as medication_router
from backend.seed import seed_medications_if_empty

DOCS_DIR = _root / "docs"

app = FastAPI(
    title="Medication Information API",
    description="Provides neutral, educational medication information. Auth: register, login, JWT. History is user-specific.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(medication_router)


@app.get("/api")
def api_info():
    """JSON discovery for clients / tools."""
    return {
        "message": "MediFlix Medication Information API",
        "docs": "/docs",
        "website": "/",
        "create_account": 'POST /auth/register with body: { "email": "you@example.com", "password": "yourpassword" } (min 8 chars)',
        "login": "POST /auth/login with same email & password to get a token",
        "endpoints": {
            "register": "POST /auth/register — create account (email + password)",
            "login": "POST /auth/login — get JWT token",
            "me": "GET /auth/me (Bearer token)",
            "medications": "GET /medications",
            "medication_by_id": "GET /medications/{id}",
            "create_medication": "POST /medications",
            "update_medication": "PUT /medications/{id}",
            "delete_medication": "DELETE /medications/{id}",
            "medication_search": "GET /medication?medication_name=...",
            "history": "GET /history (protected)",
            "health": "GET /health",
        },
    }


@app.get("/")
def serve_index():
    """Web UI (same files as GitHub Pages /docs)."""
    return FileResponse(DOCS_DIR / "index.html")


@app.get("/styles.css")
def serve_styles():
    return FileResponse(DOCS_DIR / "styles.css", media_type="text/css")


@app.get("/app.js")
def serve_app_js():
    return FileResponse(DOCS_DIR / "app.js", media_type="application/javascript")


@app.on_event("startup")
def on_startup():
    init_db()
    seed_medications_if_empty()
