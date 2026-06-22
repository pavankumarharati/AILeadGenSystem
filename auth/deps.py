from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from auth.jwt import decode_token
from db.session import get_db
from models.user import User
from models.workspace import Workspace

bearer = HTTPBearer(auto_error=False)

PLAN_CREDITS = {"starter": 50, "pro": 250, "agency": 500}
PAID_PLANS = {"starter", "pro", "agency"}


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer),
) -> dict:
    if not creds:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_token(creds.credentials)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return payload


async def get_current_user_record(
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> User:
    result = await db.execute(select(User).where(User.id == user["sub"]))
    db_user = result.scalar_one_or_none()
    if not db_user or not db_user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return db_user


async def get_current_workspace(
    db_user: User = Depends(get_current_user_record),
    db: AsyncSession = Depends(get_db),
) -> Workspace:
    if not db_user.workspace_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No workspace")
    result = await db.execute(select(Workspace).where(Workspace.id == db_user.workspace_id))
    workspace = result.scalar_one_or_none()
    if not workspace or not workspace.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Workspace not found")
    return workspace


def require_plan(min_plan: str):
    """Dependency factory — gate endpoints by plan tier."""
    order = ["starter", "pro", "agency"]

    async def _check(workspace: Workspace = Depends(get_current_workspace)):
        user_plan = workspace.plan or "starter"
        if user_plan not in order or order.index(user_plan) < order.index(min_plan):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Plan '{min_plan}' required. Upgrade at /api/v1/stripe/checkout",
            )
        return workspace

    return _check
