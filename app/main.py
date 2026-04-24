from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints.api import api_router
app = FastAPI(Title = "FreshRoute API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router, prefix="/api/v1/endpoints")
@app.get("/")
async def root():
    return{"status": "FreshRoute is back online"}