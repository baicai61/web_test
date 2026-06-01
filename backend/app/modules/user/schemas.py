from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., examples=["demo"])
    password: str = Field(..., examples=["123456"])


class RegisterRequest(BaseModel):
    username: str
    password: str
    phone: str | None = None


class UserInfo(BaseModel):
    id: int
    username: str
    phone: str | None = None

    class Config:
        from_attributes = True


class TokenData(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserInfo
