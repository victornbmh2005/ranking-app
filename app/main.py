import os
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.database import create_db_and_tables
from app.routers.candidates import router as candidates_router

from app.routers.tournaments import router as tournaments_router
from app.routers.matches import router as matches_router

# Importa models pra registrar no metadata (tabelas)
from app.models import Candidate, Tournament, Participant, Match  # noqa: F401

app = FastAPI(title="Ranking App API", version="0.1.0")

# =========================
# CORS
# (permite front separado: Live Server 5500, React 3000, etc.)
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    # Se quiser liberar QUALQUER porta local no dev, descomenta isso:
    # allow_origin_regex=r"^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# Uploads (salva em /uploads e serve em /uploads/<arquivo>)
# =========================
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# =========================
# Startup (cria tabelas)
# =========================
@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/")
def root():
    return {"status": "ok"}

# =========================
# Routers da API
# =========================
app.include_router(candidates_router)
app.include_router(tournaments_router)
app.include_router(matches_router)

# =========================
# Endpoint de upload de imagem
# =========================
@app.post("/upload-image")
async def upload_image(request: Request, file: UploadFile = File(...)):
    # valida content-type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")

    data = await file.read()

    # limite simples: 5MB
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Max size is 5MB")

    # valida extensão
    ext = os.path.splitext(file.filename or "")[1].lower()
    allowed = [".png", ".jpg", ".jpeg", ".webp", ".gif"]
    if ext not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported image extension. Allowed: {allowed}",
        )

    # nome único
    filename = f"{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / filename
    path.write_bytes(data)

    # monta URL usando o host real da requisição (localhost ou 127.0.0.1)
    base_url = str(request.base_url).rstrip("/")
    return {"url": f"{base_url}/uploads/{filename}"}
