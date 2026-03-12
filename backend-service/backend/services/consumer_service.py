import asyncio
import json
import logging


from confluent_kafka.aio import AIOConsumer
from backend.core.config import KAFKA_BOOTSTRAP
from backend.services.connection_manager import ConnectionManager


logger = logging.getLogger(__name__)


class BackendConsumer:
    def __init__(self, topic: str, group_id: str, manager: ConnectionManager):
        self.topic = topic
        self.group_id = group_id
        self.manager = manager

        logger.info(f"Consumer {self} initialisiert für {self.topic}...")


    async def start_consumer(self):
        logger.info(f"Starte Consumer {self} für Topic {self.topic}...")

        consumer = AIOConsumer({
            "bootstrap.servers": KAFKA_BOOTSTRAP,
            "group.id": self.group_id,
            "auto.offset.reset": 'latest',
            "fetch.wait.max.ms": 5,
            "fetch.min.bytes": 1,
        })

        await consumer.subscribe([self.topic])

        try:
            while True:
                msg = await consumer.poll(1)

                if msg is None:
                    continue

                if msg.error():
                    logger.error(f"Kafka ERROR auf {self.topic}: {msg.error()}")
                    continue

                try:
                    payload = json.loads(msg.value().decode("utf-8"))

                    if payload:
                        logger.info(f"Sende Payload: {payload} aus Topic: {self.topic} an Frontend")
                        await self.manager.broadcast(payload)
                except Exception as e:
                    logger.error(f"Fehler bei {self.topic}: {e}")
        except asyncio.CancelledError:
            logger.info(f"Consumer {self} für Topic {self.topic} gestoppt")
        finally:
            await consumer.unsubscribe()
            await consumer.close()