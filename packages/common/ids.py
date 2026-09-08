import secrets
import time


def new_id(prefix="v"): return f"{prefix}_{int(time.time()*1000):x}{secrets.token_hex(4)}"
