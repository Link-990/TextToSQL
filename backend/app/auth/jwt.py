"""JWT 与 FastAPI 鉴权依赖（教程 §11.3，逻辑集中在此文件）。"""
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.config import get_settings

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

# tokenUrl 仅用于 Swagger 上的 "Authorize" 按钮，实际登录路由见 routers/auth
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


class TokenPayload(BaseModel):
    sub: str
    exp: int


class CurrentUser(BaseModel):
    sys_user_id: str


def hash_password(plain: str) -> str:
    return pwd_ctx.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_ctx.verify(plain, hashed)


def create_access_token(sys_user_id: str) -> str:
    s = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(minutes=s.jwt_expire_minutes)
    payload = {"sub": str(sys_user_id), "exp": int(expire.timestamp())}
    return jwt.encode(payload, s.jwt_secret, algorithm=s.jwt_algorithm)


def get_current_user(token: str = Depends(oauth2_scheme)) -> CurrentUser:
    """从 Authorization: Bearer <token> 解析当前登录用户（sys_users.id）。"""
    s = get_settings()
    creds_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, s.jwt_secret, algorithms=[s.jwt_algorithm])
        sys_user_id: Optional[str] = payload.get("sub")
        if not sys_user_id:
            raise creds_exc
        return CurrentUser(sys_user_id=sys_user_id)
    except JWTError:
        raise creds_exc
