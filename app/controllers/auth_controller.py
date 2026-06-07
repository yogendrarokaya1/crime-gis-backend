from fastapi import HTTPException, status
from pydantic import BaseModel, EmailStr
from datetime import datetime
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from app.models.user_model import User, UserRole
from app.utils.jwt_handler import create_access_token, get_email_from_token

# ── Password Hashing ──────────────────────────
pwd_context   = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# ── Request Schemas ───────────────────────────
class RegisterRequest(BaseModel):
    full_name: str
    email:     EmailStr
    password:  str
    role:      UserRole = UserRole.USER


class LoginRequest(BaseModel):
    email:    str
    password: str


# ── Register ──────────────────────────────────
async def register_user(data: RegisterRequest) -> dict:
    # Check if email already exists
    existing = await User.find_one(User.email == data.email)
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Create new user
    user = User(
        full_name     = data.full_name,
        email         = data.email,
        password_hash = hash_password(data.password),
        role          = data.role,
    )
    await user.insert()

    return {
        "success": True,
        "message": "Registered successfully",
        "data": {
            "id":        str(user.id),
            "full_name": user.full_name,
            "email":     user.email,
            "role":      user.role,
        }
    }


# ── Login ─────────────────────────────────────
async def login_user(email: str, password: str) -> dict:
    # Find user by email
    user = await User.find_one(User.email == email)

    # Check email and password
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Check if account is active
    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is deactivated"
        )

    # Update last login time
    user.last_login = datetime.utcnow()
    await user.save()

    # Create JWT token
    token = create_access_token({
        "sub":  user.email,
        "role": user.role
    })

    return {
        "success":      True,
        "access_token": token,
        "token_type":   "bearer",
        "data": {
            "id":        str(user.id),
            "full_name": user.full_name,
            "email":     user.email,
            "role":      user.role,
        }
    }


# ── Get Current User ──────────────────────────
async def get_current_user(token: str) -> User:
    email = get_email_from_token(token)
    user  = await User.find_one(User.email == email)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )
    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is deactivated"
        )
    return user


# ── Get Me ────────────────────────────────────
async def get_me(current_user: User) -> dict:
    return {
        "success": True,
        "data": {
            "id":        str(current_user.id),
            "full_name": current_user.full_name,
            "email":     current_user.email,
            "role":      current_user.role,
            "last_login":current_user.last_login,
            "created_at":current_user.created_at,
        }
    }


# ── Require Admin ─────────────────────────────
async def require_admin(current_user: User) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return current_user