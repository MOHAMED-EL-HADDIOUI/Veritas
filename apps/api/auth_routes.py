from __future__ import annotations

from fastapi import APIRouter, HTTPException
from passlib.context import CryptContext
from pydantic import BaseModel

from packages.security.auth import ROLES, token

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
USERS: dict[str, dict] = {}
router = APIRouter()
class Reg(BaseModel): user_id: str; password: str; tenant_id: str = "default"; role: str = "RESEARCHER"
class Log(BaseModel): user_id: str; password: str
@router.post("/v1/auth/register")
def register(b: Reg):
    if b.role not in ROLES: raise HTTPException(422, "bad role")
    if b.user_id in USERS: raise HTTPException(409, "exists")
    USERS[b.user_id] = {"hash": pwd.hash(b.password), "tenant": b.tenant_id, "role": b.role}
    return {"user_id": b.user_id, "tenant": b.tenant_id, "role": b.role}
@router.post("/v1/auth/login")
def login(b: Log):
    u = USERS.get(b.user_id)
    if not u or not pwd.verify(b.password, u["hash"]): raise HTTPException(401, "invalid credentials")
    return {"access_token": token(b.user_id, u["tenant"], u["role"]), "token_type": "bearer"}
