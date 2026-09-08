import os

PG = {"host": os.getenv("VERITAS_PG_HOST", "127.0.0.1"), "port": int(os.getenv("VERITAS_PG_PORT", "5434")),
      "user": "postgres", "password": "veritas", "database": "veritas"}
REDIS = {"host": os.getenv("VERITAS_REDIS_HOST", "localhost"), "port": int(os.getenv("VERITAS_REDIS_PORT", "6381"))}
NEO4J = os.getenv("VERITAS_NEO4J_URI", "bolt://localhost:7687")
KAFKA = os.getenv("VERITAS_KAFKA", "localhost:9094")
MINIO = os.getenv("VERITAS_MINIO", "http://localhost:9002")
OPENSEARCH = os.getenv("VERITAS_OPENSEARCH", "http://localhost:9200")
TEMPORAL = os.getenv("VERITAS_TEMPORAL", "localhost:7632")
import socket


def reachable(host, port, timeout=3) -> bool:
    s = socket.socket(); s.settimeout(timeout)
    try: s.connect((host, int(port))); return True
    except Exception: return False
    finally: s.close()
def _split(url: str, default_host: str, default_port: int) -> tuple[str, int]:
    try:
        rest = url.split("://", 1)[-1]
        if ":" in rest: h, p = rest.rsplit(":", 1); return h, int(p)
        return rest, default_port
    except Exception: return default_host, default_port
def kafka_reachable() -> bool:
    h, p = _split(KAFKA, "localhost", 9094); return reachable(h, p)
