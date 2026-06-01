from typing import Optional

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.common.response import BusinessError
from app.common.security import decode_token
from app.database import get_db
from app.modules.user.models import User


def get_current_user_id(
    authorization: Optional[str] = Header(None),
) -> int:
    if not authorization or not authorization.startswith("Bearer "):
        raise BusinessError(401, "AUTH_FAILED")
    token = authorization.removeprefix("Bearer ")
    user_id = decode_token(token)
    if not user_id:
        raise BusinessError(401, "AUTH_FAILED")
    return int(user_id)


def get_optional_user_id(
    authorization: Optional[str] = Header(None),
) -> Optional[int]:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.removeprefix("Bearer ")
    user_id = decode_token(token)
    return int(user_id) if user_id else None


def get_current_user(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise BusinessError(401, "AUTH_FAILED")
    return user
