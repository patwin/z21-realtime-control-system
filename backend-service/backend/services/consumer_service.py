import asyncio
import json
import logging


from confluent_kafka.aio import AIOConsumer
from backend.core.config import KAFKA_BOOTSTRAP
from backend.services.connection_manager import ConnectionManager


logger = logging.getLogger(__name__)


class BackendConsumer:
    """
    Asynchroner Consumer für das Backend.
    Liest kontinuierlich Daten (Telemetrie oder Lok-Status) aus den abonnierten Topic
    und sendet diese an alle verbundenen Clients.
    """

    def __init__(self, topic: str, group_id: str, manager: ConnectionManager):
        """
        Initialisiert den Consumer mit den notwendigen Konfigurationen.

        :param topic:       Das Topic, das abonniert werden soll (z21.telemetry oder z21.status)
        :param group_id:    Unique Group ID für das Offset-Tracking.
        :param manager:     Der zuständige WebSocket-ConnectionManager für den Daten-Broadcast.
        """
        self.topic = topic
        self.group_id = group_id
        self.manager = manager

        logger.info(f"Consumer {self} initialisiert für {self.topic}...")


    async def start_consumer(self):
        """
        Startet die asynchrone Endlosschleife. Eingehende Nachrichten werden sofort dekodiert und über den
        ConnectionManager an das Frontend gesendet.
        :return:
        """
        logger.info(f"Starte Consumer {self} für Topic {self.topic}...")

        consumer = AIOConsumer({
            "bootstrap.servers": KAFKA_BOOTSTRAP,
            "group.id": self.group_id,
            "auto.offset.reset": "latest",      # Veraltete Befehle werden ignoriert (z.B. nach Neustart), nur aktuelle ausführen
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