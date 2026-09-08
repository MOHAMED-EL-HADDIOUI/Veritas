import pathlib

import pg8000.dbapi as pg
import pytest

from tests.integration.live.hosts import PG, reachable

pytestmark = pytest.mark.skipif(not reachable(PG["host"], PG["port"]), reason="no live postgres")
def conn(db="veritas"):
    return pg.connect(**{**PG, "database": db}, timeout=15)
def test_migrations_and_crud():
    sql = pathlib.Path("infrastructure/postgres/migrations/001_init.sql").read_text()
    sql += "\n" + pathlib.Path("infrastructure/postgres/migrations/002_upgrade.sql").read_text()
    c = conn(); cur = c.cursor()
    for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
        try: cur.execute(stmt)
        except Exception: c.rollback()
    c.commit()
    cur.execute("INSERT INTO sources(id, tenant_id, title, data) VALUES('live-s','t','T','{}') ON CONFLICT (id) DO UPDATE SET title='T'")
    cur.execute("INSERT INTO documents(id, source_id, content_hash, text) VALUES('live-d','live-s','h','hello') ON CONFLICT (id) DO UPDATE SET text='hello'")
    cur.execute("UPDATE documents SET text='hello2' WHERE id='live-d'")
    cur.execute("SELECT text FROM documents WHERE id='live-d'")
    assert cur.fetchone()[0] == "hello2"
    c.commit(); c.close()
def test_transaction_rollback():
    c = conn(); c.autocommit = False; cur = c.cursor()
    cur.execute("INSERT INTO sources(id, title, data) VALUES('live-rb','R','{}') ON CONFLICT (id) DO NOTHING")
    c.rollback()
    cur.execute("SELECT count(*) FROM sources WHERE id='live-rb'")
    assert cur.fetchone()[0] == 0; c.close()
def test_vector_and_indexes():
    c = conn(); cur = c.cursor()
    cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
    cur.execute("CREATE TABLE IF NOT EXISTS live_vec(id TEXT PRIMARY KEY, embedding vector(3))")
    cur.execute("INSERT INTO live_vec VALUES('a','[1,0,0]'),('b','[0,1,0]') ON CONFLICT (id) DO NOTHING")
    cur.execute("SELECT id FROM live_vec ORDER BY embedding <=> '[1,0,0]' LIMIT 1")
    assert cur.fetchone()[0] == "a"
    cur.execute("CREATE INDEX IF NOT EXISTS ix_live_vec_id ON live_vec(id)")
    cur.execute("SELECT indexname FROM pg_indexes WHERE tablename='documents'")
    names = {r[0] for r in cur.fetchall()}
    assert names, "expected indexes on documents"
    c.commit(); c.close()
