from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from packages.common.ids import new_id

TOPICS = ["source.created","source.updated","source.deleted","document.ingested","document.parsed","document.chunked","document.embedded","retrieval.requested","retrieval.completed","claim.extracted","claim.verified","contradiction.detected","answer.generated","answer.verified","review.created","review.completed"]
class Event(BaseModel):
    event_type: str
    event_version: int = 1
    event_id: str = Field(default_factory=lambda: new_id("ev"))
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    trace_id: str = "-"
    payload: dict = {}
class InMemoryBus:
    def __init__(self): self.events: list[Event] = []; self.dlq: list[Event] = []
    def publish(self, e: Event):
        assert e.event_type in TOPICS, f"unknown topic {e.event_type}"
        self.events.append(e); return e
BUS = InMemoryBus()
