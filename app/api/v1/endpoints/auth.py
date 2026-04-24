from fastapi import APIRouter
from app.schemas.auth import LoginRequest,TokenResponse
router = APIRouter()
@router.post("/login", 
response_model=TokenResponse)
async def login(data: LoginRequest):
    return{"access_token":"...","token_type":"bearer"}