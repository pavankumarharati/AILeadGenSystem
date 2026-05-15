from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid

router = APIRouter(prefix="/api/v1/workspaces", tags=["workspaces"])

# In-memory store until DB is connected
_workspaces: dict = {}


class WorkspaceCreate(BaseModel):
    name: str
    owner_email: str
    plan: str = "plus"


class WorkspaceOut(BaseModel):
    id: str
    name: str
    owner_email: str
    plan: str
    credits_remaining: int


@router.post("/", response_model=WorkspaceOut)
async def create_workspace(req: WorkspaceCreate):
    wid = str(uuid.uuid4())
    credits = {"plus": 100, "pro": 250, "ultra": 500}.get(req.plan, 100)
    ws = {
        "id": wid,
        "name": req.name,
        "owner_email": req.owner_email,
        "plan": req.plan,
        "credits_remaining": credits,
    }
    _workspaces[wid] = ws
    return ws


@router.get("/{workspace_id}", response_model=WorkspaceOut)
async def get_workspace(workspace_id: str):
    ws = _workspaces.get(workspace_id)
    if not ws:
        raise HTTPException(404, "Workspace not found")
    return ws


@router.get("/")
async def list_workspaces():
    return list(_workspaces.values())
