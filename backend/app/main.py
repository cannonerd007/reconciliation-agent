from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import router as reconcile_router
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Automated cross-system data reconciliation pipeline with confidence scores and 100% explainability.",
)

# Set up CORS middleware for React frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(reconcile_router, prefix=f"{settings.API_V1_STR}/reconcile", tags=["Reconciliation"])


@app.get("/")
def root():
    return {
        "message": "AI Reconciliation Agent API is running",
        "docs_url": "/docs",
        "health": f"{settings.API_V1_STR}/reconcile/health",
    }
