from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.core.security import decode_token
from app.core.config import STAFF_ROLES

security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    if not credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = decode_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.username == payload.get("sub")).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def decode_websocket_token(token: str) -> dict | None:
    """WebSocket handshake auth (browsers cannot set Bearer headers)."""
    return decode_token(token)


def is_staff(user: User) -> bool:
    return user.role in STAFF_ROLES


def require_staff(user: User = Depends(get_current_user)) -> User:
    if not is_staff(user):
        raise HTTPException(status_code=403, detail="Staff access required")
    return user


def require_role(*roles: str):
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user

    return checker


def assert_can_view(user: User, owner_id: int | None) -> None:
    """Students may only read their own records; staff may read all."""
    if is_staff(user):
        return
    if owner_id is None or owner_id != user.id:
        raise HTTPException(status_code=404, detail="Resource not found")
