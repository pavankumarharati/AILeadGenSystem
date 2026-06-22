from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.deps import get_current_user_record, get_current_workspace
from db.session import get_db
from models.user import User
from models.workspace import Workspace

router = APIRouter(prefix="/api/v1/workspaces", tags=["workspaces"])


class WorkspaceUpdate(BaseModel):
    name: str | None = None


class WorkspaceOut(BaseModel):
    id: str
    name: str
    owner_email: str
    plan: str
    credits_remaining: int
    subscription_status: str


def _serialize_workspace(workspace: Workspace) -> dict:
    return {
        "id": str(workspace.id),
        "name": workspace.name,
        "owner_email": workspace.owner_email,
        "plan": workspace.plan or "starter",
        "credits_remaining": int(workspace.credits_remaining or 0),
        "subscription_status": workspace.subscription_status or "trialing",
    }


@router.get("/me", response_model=WorkspaceOut)
async def get_my_workspace(workspace: Workspace = Depends(get_current_workspace)):
    return _serialize_workspace(workspace)


@router.put("/me", response_model=WorkspaceOut)
async def update_my_workspace(
    req: WorkspaceUpdate,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    if req.name is not None:
        name = req.name.strip()
        if not name:
            raise HTTPException(400, "Workspace name cannot be empty")
        workspace.name = name
    db.add(workspace)
    await db.commit()
    await db.refresh(workspace)
    return _serialize_workspace(workspace)


@router.post("/", response_model=WorkspaceOut)
async def ensure_workspace(
    user: User = Depends(get_current_user_record),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Workspace).where(Workspace.id == user.workspace_id))
    workspace = result.scalar_one_or_none()
    if not workspace:
        workspace = Workspace(
            name=user.full_name or user.email.split("@")[0],
            owner_email=user.email,
            plan="starter",
            credits_remaining="50",
            subscription_status="trialing",
        )
        db.add(workspace)
        await db.flush()
        user.workspace_id = workspace.id
    await db.commit()
    await db.refresh(workspace)
    return _serialize_workspace(workspace)


@router.get("/{workspace_id}", response_model=WorkspaceOut)
async def get_workspace(
    workspace_id: str,
    workspace: Workspace = Depends(get_current_workspace),
):
    if workspace_id != str(workspace.id):
        raise HTTPException(404, "Workspace not found")
    return _serialize_workspace(workspace)


@router.get("/")
async def list_workspaces(workspace: Workspace = Depends(get_current_workspace)):
    return [_serialize_workspace(workspace)]
