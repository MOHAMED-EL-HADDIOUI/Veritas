from __future__ import annotations

import os


def get(name: str, default="") -> str: return os.getenv(name, default)
USE_PG = bool(os.getenv("DATABASE_URL", "").startswith(("postgres", "postgresql")))
NEO4J_URI = os.getenv("NEO4J_URI", "")
OPENSEARCH_URL = os.getenv("OPENSEARCH_URL", "")
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "")
S3_ENDPOINT = os.getenv("S3_ENDPOINT", "")
REDIS_URL = os.getenv("REDIS_URL", "")
TEMPORAL_HOST = os.getenv("TEMPORAL_HOST", "")
