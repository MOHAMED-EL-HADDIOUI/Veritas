from __future__ import annotations

"""Object storage: S3/MinIO via boto3 when configured, else local ./objectstore/ dir."""
import pathlib

from packages.adapters import settings as S

LOCAL = pathlib.Path("./objectstore"); LOCAL.mkdir(exist_ok=True)
class ObjectStore:
    def __init__(self): self.backend = "s3" if (S.S3_ENDPOINT or __import__("os").getenv("AWS_BUCKET", "")) else "local"
    def put(self, key: str, data: bytes) -> str:
        if ".." in key.replace("\\", "/").split("/"): raise ValueError("path traversal rejected")
        if len(data) > 50 * 1024 * 1024: raise ValueError("object too large")
        if self.backend == "s3":
            import os

            import boto3
            s3 = boto3.client("s3", endpoint_url=S.S3_ENDPOINT or None)
            s3.put_object(Bucket=os.getenv("AWS_BUCKET", "veritas"), Key=key, Body=data)
            return f"s3://{os.getenv('AWS_BUCKET', 'veritas')}/{key}"
        p = LOCAL / key; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
        return str(p)
    def get(self, key: str) -> bytes:
        if self.backend == "s3":
            import os

            import boto3
            s3 = boto3.client("s3", endpoint_url=S.S3_ENDPOINT or None)
            return s3.get_object(Bucket=os.getenv("AWS_BUCKET", "veritas"), Key=key)["Body"].read()
        return (LOCAL / key).read_bytes()
