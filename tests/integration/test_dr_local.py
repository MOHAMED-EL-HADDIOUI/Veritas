import asyncio
import pathlib

from apps.api.service import ask, ingest_text
from packages.evidence.store import STORE
from packages.observability.cost import SEMCACHE


def test_backup_destroy_restore_integrity(tmp_path, monkeypatch):
    async def go():
        STORE.reset(); SEMCACHE.reset()
        await ingest_text("dr.txt", "DR probe fact alpha is TRUE. Section 1.", "DR", tenant="dr")
        return await ask("Is DR probe fact alpha true?", tenant="dr")
    out = asyncio.run(go())
    assert out["decision"] in ("ANSWER", "ANSWER_WITH_CAVEATS", "PARTIAL_ANSWER")
    import scripts.backup as B
    monkeypatch.chdir(tmp_path)
    (tmp_path / "veritas.db").write_bytes(b"fake-db")
    (tmp_path / "objectstore").mkdir(); (tmp_path / "objectstore" / "x").write_bytes(b"x")
    dest = B.backup(str(tmp_path / "b.tar.gz"))
    assert pathlib.Path(dest).exists()
    (tmp_path / "veritas.db").unlink()  # destroy
    B.restore(str(tmp_path / "b.tar.gz"))
    assert (tmp_path / "veritas.db").exists()  # restored
    from packages.verification.integrity import check
    assert check()["counts"]["chunks"] >= 1  # memory graph intact; store untouched by disk destroy
