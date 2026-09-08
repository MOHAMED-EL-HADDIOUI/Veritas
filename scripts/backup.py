from __future__ import annotations

"""Backup/restore: sqlite file + objectstore dir + config json."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import tarfile

ROOT = pathlib.Path(".")
def backup(dest="backup-veritas.tar.gz"):
    with tarfile.open(dest, "w:gz") as t:
        for p in ["veritas.db", "objectstore", "datasets", "packages/ai/model_config.yaml"]:
            q = ROOT / p
            if q.exists(): t.add(str(q), arcname=p)
    return dest
def restore(src="backup-veritas.tar.gz"):
    with tarfile.open(src) as t: t.extractall(".")
    return True
if __name__ == "__main__":
    print(backup() if (len(sys.argv) < 2 or sys.argv[1] == "backup") else restore(sys.argv[1] if len(sys.argv) > 2 else "backup-veritas.tar.gz"))
