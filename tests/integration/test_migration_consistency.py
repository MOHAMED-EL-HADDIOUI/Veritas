import pathlib
import re

from apps.api import db


def _sql_tables():
    sql = pathlib.Path("infrastructure/postgres/migrations/001_init.sql").read_text()
    tables = {}
    for m in re.finditer(r"CREATE TABLE IF NOT EXISTS (\w+)\((.*?)\);", sql, re.DOTALL):
        cols = {}
        for cm in re.finditer(r"(\w+)\s+(TEXT|INT|FLOAT|TIMESTAMPTZ|SERIAL|JSONB)", m.group(2)):
            cols[cm.group(1)] = cm.group(2)
        tables[m.group(1)] = cols
    return tables


TYPEMAP = {"String": "TEXT", "Text": "TEXT", "Integer": "INT", "Float": "FLOAT",
           "DateTime": "TIMESTAMPTZ", "JSON": "JSONB"}


def test_migration_covers_models():
    tables = _sql_tables()
    for cls in (db.SourceRow, db.DocumentRow, db.ClaimRow, db.EvidenceRow, db.ReviewRow, db.AnswerRow):
        model_cols = {c.name: TYPEMAP.get(type(c.type).__name__, "?") for c in cls.__table__.columns if c.name != "created_at"}
        sql_cols = tables.get(cls.__tablename__, {})
        missing = set(model_cols) - set(sql_cols)
        assert not missing, f"{cls.__tablename__} missing from migration: {missing}"
        for col, typ in model_cols.items():
            if col == "id" and cls.__tablename__ == "audit_logs":
                continue
            assert sql_cols.get(col) == typ, f"{cls.__tablename__}.{col}: model {typ} vs migration {sql_cols.get(col)}"
