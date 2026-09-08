from __future__ import annotations

import datetime
import os
from typing import Any

from sqlalchemy import JSON, Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

URL = os.getenv("DATABASE_URL", "sqlite:///./veritas.db")
engine = create_engine(URL, future=True)
Session = sessionmaker(bind=engine, future=True)
Base: Any = declarative_base()
class Row(Base):
    __abstract__ = True
    id = Column(String, primary_key=True)
    tenant_id = Column(String, default="default", index=True)
class SourceRow(Row):
    __tablename__ = "sources"
    type = Column(String, default="document"); uri = Column(String, default="")
    title = Column(String, default=""); data = Column(JSON, default=dict)
class DocumentRow(Row):
    __tablename__ = "documents"
    source_id = Column(String, index=True); content_hash = Column(String, index=True)
    text = Column(Text, default=""); version = Column(Integer, default=1)
class ClaimRow(Row):
    __tablename__ = "claims"
    text = Column(Text); status = Column(String, default="UNCERTAIN", index=True); confidence = Column(Float, default=0.0)
class EvidenceRow(Row):
    __tablename__ = "evidence"
    claim_id = Column(String, index=True); source_id = Column(String, index=True)
    document_id = Column(String, index=True); quote = Column(Text); weight = Column(Float, default=0.0)
class ReviewRow(Row):
    __tablename__ = "review_tasks"
    question = Column(Text); status = Column(String, default="OPEN", index=True); payload = Column(JSON, default=dict)
class AuditRow(Row):
    __tablename__ = "audit_logs"
    what = Column(Text); created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
class AnswerRow(Row):
    __tablename__ = "answers"
    question = Column(Text); decision = Column(String, default="UNCERTAIN", index=True)
    confidence = Column(Float, default=0.0); latency_ms = Column(Float, default=0.0)
    cost_usd = Column(Float, default=0.0); model = Column(String, default="")
    payload = Column(JSON, default=dict); created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
Base.metadata.create_all(engine)
