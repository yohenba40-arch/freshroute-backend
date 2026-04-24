from fastapi import APIRouter
from .import auth, batch, freshness
api_router = APIRouter()
api_router.include_router(auth.router, prefix ="/auth", tags =["auth"])
api_router.include_router(batch.router, prefix ="/farmer", tags =["farmer"])
api_router.include_router(freshness.router, prefix ="/freshness", tags =["freshness"])
