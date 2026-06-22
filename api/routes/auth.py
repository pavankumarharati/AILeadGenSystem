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


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    plan: str
    workspace_id: str
    credits_remaining: int
    subscription_status: str


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    if len(req.password) < 8:
        raise HTTPException(status_code=400, detail="Password min 8 chars")

    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    workspace = Workspace(
        name=req.full_name or req.email.split("@")[0],
        owner_email=req.email,
        plan="starter",
        credits_remaining="50",
        subscription_status="trialing",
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

    token = create_access_token({"sub": str(user.id), "email": user.email})
    return TokenResponse(
        access_token=token,
        user_id=str(user.id),
        email=user.email,
        plan=workspace.plan,
        workspace_id=str(workspace.id),
        credits_remaining=int(workspace.credits_remaining or 0),
        subscription_status=workspace.subscription_status or "trialing",
    )


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    ws_result = await db.execute(select(Workspace).where(Workspace.id == user.workspace_id))
    ws = ws_result.scalar_one_or_none()
    plan = ws.plan if ws else "starter"

    token = create_access_token({"sub": str(user.id), "email": user.email})
    return TokenResponse(
        access_token=token,
        user_id=str(user.id),
        email=user.email,
        plan=plan,
        workspace_id=str(ws.id) if ws else "",
        credits_remaining=int((ws.credits_remaining if ws else "0") or 0),
        subscription_status=(ws.subscription_status if ws else "trialing") or "trialing",
    )


@router.get("/me")
async def me(user: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user["sub"]))
    db_user = result.scalar_one_or_none()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    ws_result = await db.execute(select(Workspace).where(Workspace.id == db_user.workspace_id))
    workspace = ws_result.scalar_one_or_none()
    return {
        "user_id": str(db_user.id),
        "email": db_user.email,
        "full_name": db_user.full_name,
        "workspace_id": str(workspace.id) if workspace else "",
        "plan": workspace.plan if workspace else "starter",
        "credits_remaining": int((workspace.credits_remaining if workspace else "0") or 0),
        "subscription_status": (workspace.subscription_status if workspace else "trialing") or "trialing",
    }
