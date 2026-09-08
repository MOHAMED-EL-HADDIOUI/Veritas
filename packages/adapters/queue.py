from __future__ import annotations

"""Kafka producer with in-memory fallback (same versioned Event schema, idempotent consumers)."""
from packages.adapters import settings as S
from packages.common.events import BUS, Event


class Queue:
    def __init__(self): self.backend = "kafka" if S.KAFKA_BOOTSTRAP else "memory"
    async def publish(self, event: Event):
        if self.backend == "kafka":
            try:
                from aiokafka import AIOKafkaProducer
                p = AIOKafkaProducer(bootstrap_servers=S.KAFKA_BOOTSTRAP)
                await p.start()
                try: await p.send_and_wait(event.event_type, event.model_dump_json().encode())
                finally: await p.stop()
                return
            except Exception: self.backend = "kafka-fallback-memory"
        BUS.publish(event)
QUEUE = Queue()
