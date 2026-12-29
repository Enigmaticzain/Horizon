from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .config import settings
from .db import Base, engine
from . import models  # noqa: F401 — register tables
from .routers import auth, users, organizations, projects, files, collaboration
from .rate_limit import api_limiter, client_key

if len(settings.SECRET_KEY.encode("utf-8")) < 32:
    raise RuntimeError("SECRET_KEY must contain at least 32 bytes; use a cryptographically random value")

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Horizon API", version="0.1.0", description="Engineering collaboration, preservation, and continuous evolution.")

origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False,
                   allow_methods=["*"], allow_headers=["*"])

@app.middleware("http")
async def security_headers(request: Request, call_next):
    if request.url.path.startswith("/api/") and request.url.path != "/api/health":
        try:
            api_limiter.check(f"api:{client_key(request)}")
        except HTTPException as exc:
            response = JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["Referrer-Policy"] = "no-referrer"
            return response
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(organizations.router)
app.include_router(projects.router)
app.include_router(files.router)
app.include_router(collaboration.router)

@app.get("/health")
@app.get("/api/health")
def health():
    return {"status": "ok", "service": "horizon-api", "storage": "content-addressed-local"}

@app.get("/")
def root():
    return {"name": "HORIZON — by SZM", "api": "/docs", "version": "0.1.0"}

@app.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    # Do not include exception details or file contents in public error responses/logs.
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
