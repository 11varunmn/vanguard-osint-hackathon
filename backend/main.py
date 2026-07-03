from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from core.config import settings
from core.database import init_db
from core.neo4j import close_neo4j
from core.auth import create_access_token

from api.routes.routes import router
from schemas.schemas import LoginRequest, TokenResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_neo4j()


app = FastAPI(
    title="Vanguard OSINT API",
    version="0.9.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API routes
app.include_router(router, prefix="/api/v1")


# ---------------- LOGIN ----------------

@app.post("/auth/login", response_model=TokenResponse)
async def login(body: LoginRequest):

    VALID_EMAIL = "analyst@vanguard"
    VALID_PASSWORD = "Vanguard@123"

    if (
        body.email.strip() != VALID_EMAIL
        or body.password.strip() != VALID_PASSWORD
    ):
        raise HTTPException(
            status_code=401,
            detail="ACCESS DENIED - INVALID ANALYST CREDENTIALS"
        )


    token = create_access_token(
        data={
            "sub": "vanguard-analyst",
            "email": body.email
        }
    )

    return TokenResponse(
        access_token=token
    )



# ---------------- HEALTH ----------------

@app.get("/health")
async def health():

    return {
        "status": "ok",
        "app": settings.app_name,
        "version": "0.9.0"
    }



@app.get("/")
async def root():

    return {
        "name": "Vanguard OSINT API",
        "docs": "/docs",
        "health": "/health"
    }