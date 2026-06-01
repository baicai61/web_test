from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.deps import get_current_user
from app.common.response import BusinessError, ok
from app.common.security import create_access_token, hash_password, verify_password
from app.database import get_db
from app.modules.user.models import User
from app.modules.user.schemas import LoginRequest, RegisterRequest, TokenData, UserInfo

router = APIRouter(prefix="/auth", tags=["用户认证"])


@router.post("/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == body.username).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise BusinessError(401, "AUTH_FAILED")
    token = create_access_token(str(user.id))
    return ok(TokenData(
        access_token=token,
        user=UserInfo.model_validate(user),
    ).model_dump())


@router.post("/register")
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == body.username).first():
        raise BusinessError(400, "USERNAME_EXISTS")
    user = User(username=body.username, password_hash=hash_password(body.password), phone=body.phone)
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(str(user.id))
    return ok(TokenData(
        access_token=token,
        user=UserInfo.model_validate(user),
    ).model_dump())


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return ok(UserInfo.model_validate(user).model_dump())
