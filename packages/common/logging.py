import json
import logging
import sys
import time


def get_logger(service: str):
    lg = logging.getLogger(service)
    if not lg.handlers:
        h = logging.StreamHandler(sys.stdout); lg.addHandler(h); lg.setLevel(logging.INFO)
    return lg
def log_event(logger, level, msg, trace_id="-", tenant_id="-", user_id="-", operation="-", latency_ms=0, error=None):
    logger.log(getattr(logging, level.upper(), 20), json.dumps({"timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "service": logger.name, "level": level, "trace_id": trace_id, "tenant_id": tenant_id, "user_id": user_id, "operation": operation, "latency": latency_ms, "error": error, "msg": msg}))
