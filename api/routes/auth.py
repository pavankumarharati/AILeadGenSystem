from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from auth.jwt import hash_password, verify_password, create_access_token
from auth.deps import get_current_user
from db.session import get_db
from models.user import User
from models.workspace import Workspace

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str = ""
    plan: str = "starter"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    plan: str


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    if len(req.password) < 8:
        raise HTTPException(status_code=400, detail="Password min 8 chars")

    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    credits = {"starter": "50", "pro": "250", "agency": "500"}.get(req.plan, "50")
    workspace = Workspace(
        name=req.full_name or req.email.split("@")[0],
        owner_email=req.email,
        plan=req.plan,
        credits_remaining=credits,
    )
    db.add(workspace)
    await db.flush()

    user = User(
        email=req.email,
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
        workspace_id=workspace.id,
    )
    db.add(user)
    await db.commit()

    token = create_access_token({"sub": str(user.id), "email": user.email, "plan": req.plan})
    return TokenResponse(access_token=token, user_id=str(user.id), email=user.email, plan=req.plan)


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    ws_result = await db.execute(select(Workspace).where(Workspace.owner_email == user.email))
    ws = ws_result.scalar_one_or_none()
    plan = ws.plan if ws else "starter"

    token = create_access_token({"sub": str(user.id), "email": user.email, "plan": plan})
    return TokenResponse(access_token=token, user_id=str(user.id), email=user.email, plan=plan)


@router.get("/me")
async def me(user: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user["email"]))
    db_user = result.scalar_one_or_none()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"user_id": str(db_user.id), "email": db_user.email, "full_name": db_user.full_name, "plan": user["plan"]}
