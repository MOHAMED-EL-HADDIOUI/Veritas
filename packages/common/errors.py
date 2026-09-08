from typing import Any


def err(code: str, message: str, request_id: str = "-", details: dict | None = None) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "request_id": request_id, "details": details or {}}}
