from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.controllers.auth_controller import (
    register_user,
    login_user,
    get_me,
    RegisterRequest,
)
from app.middleware.auth_middleware import get_current_active_user
from app.models.user_model import User

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


# ── Register ──────────────────────────────────
@router.post("/register", status_code=201)
async def register(data: RegisterRequest):
    return await register_user(data)


# ── Login ─────────────────────────────────────
@router.post("/login")
async def login(form: OAuth2PasswordRequestForm = Depends()):
    return await login_user(form.username, form.password)


# ── Get Current User ──────────────────────────
@router.get("/me")
async def me(current_user: User = Depends(get_current_active_user)):
    return await get_me(current_user)