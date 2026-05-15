from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth.jwt import decode_token

bearer = HTTPBearer(auto_error=False)

PLAN_CREDITS = {"starter": 50, "plus": 100, "pro": 250, "agency": 500}


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer),
) -> dict:
    if not creds:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    payload = decode_token(creds.credentials)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return payload


def require_plan(min_plan: str):
    """Dependency factory — gate endpoints by plan tier."""
    order = ["starter", "plus", "pro", "agency"]

    def _check(user: dict = Depends(get_current_user)):
        user_plan = user.get("plan", "starter")
        if order.index(user_plan) < order.index(min_plan):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Plan '{min_plan}' required. Upgrade at /api/v1/stripe/checkout",
            )
        return user

    return _check
