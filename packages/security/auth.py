from __future__ import annotations

import urllib.parse

from jose import jwt

SECRET="veritas-dev-secret"; ALGO="HS256"
ROLES=["OWNER","ADMIN","RESEARCHER","ANALYST","REVIEWER","VIEWER","API_CLIENT"]
def token(user_id, tenant_id="default", role="RESEARCHER"):
    return jwt.encode({"sub":user_id,"tenant":tenant_id,"role":role}, SECRET, algorithm=ALGO)
def decode(t): return jwt.decode(t, SECRET, algorithms=[ALGO])
ALLOW_HOSTS={"", "localhost"}
def assert_safe_url(raw: str):
    u = urllib.parse.urlparse(raw)
    if u.scheme not in ("https", "http"): raise ValueError("scheme not allowed")
    return u
