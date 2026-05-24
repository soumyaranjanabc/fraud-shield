from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time
import logging

from backend.routers import check, report

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fraudshield")

# ── Lifespan (replaces deprecated @app.on_event) ──────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Everything BEFORE yield runs on startup
    print("✅ FraudShield API started")
    yield
    # Everything AFTER yield runs on shutdown
    print("🛑 FraudShield API shutting down")

# ── App instance ──────────────────────────────────────────
app = FastAPI(
    title="FraudShield API",
    description="Detect fraudulent apps, websites and loan traps",
    version="1.0.0",
    lifespan=lifespan,          # 👈 pass it here instead
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ──────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://fraudshield.in",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Request logger ────────────────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = round((time.time() - start) * 1000, 1)
    logger.info(f"{request.method} {request.url.path} → {response.status_code} ({duration}ms)")
    return response

# ── Global error handler ──────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": type(exc).__name__,
            "detail": str(exc),
            "path": str(request.url),
        },
    )

# ── Routers ───────────────────────────────────────────────
app.include_router(check.router,  prefix="/api/check",  tags=["Fraud Check"])
app.include_router(report.router, prefix="/api/report", tags=["Reports"])

# ── Health check ──────────────────────────────────────────
@app.get("/health", tags=["System"])
async def health():
    return {"status": "ok", "version": "1.0.0"}