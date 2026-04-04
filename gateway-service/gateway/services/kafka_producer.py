import json
import asyncio
import logging

from confluent_kafka import Producer

from gateway.core.config import KAFKA_BOOTSTRAP


logger = logging.getLogger(__name__)


def delivery_report(err, msg):
    """
    Callback-Funktion die aufgerufen wird, sobald eine Nachricht vom Broker bestätigt oder endgültig abgelehnt wurde.

    :param err: Fehlerobjekt (None, wenn Übertragung erfolgreich war).
    :param msg: Das Kafka-Nachrichtenobjekt mit Metadaten.
    """
    if err is not None:
        logger.error(f"Fehler beim Senden der Nachricht an: {msg.topic} [{msg.partition}]: {msg}: {err}")
    else:
        logger.info(f"Erfolgreich Nachricht ["
                    f"timestamp = {msg.timestamp()} "
                    f"key = {msg.key().decode('utf-8')} "
                    f"value = {msg.value().decode('utf-8')}] "
                    f"an {msg.topic()} [{msg.partition()}] gesendet.")


class Z21Producer:
    """
    Verpackt dekodierte Z21-Daten als JSON und sendet sie an das entsprechende Topic.
    """

    def __init__(self):
        """
        Initialisiert den Producer
        """
        conf = {
            "bootstrap.servers": KAFKA_BOOTSTRAP,
            "client.id": "z21-gateway",
            "linger.ms": 0,
            "acks": "1",
        }

        logger.info(f"Verbinde zu Kafka: {KAFKA_BOOTSTRAP}")
        self.producer = Producer(conf)


    def send(self, topic: str, data: dict):
        """
        Sendet ein Dictionary als JSON an das übergebene Topic.

        :param topic:   Das Ziel-Topic (z.B. z21.telemetry).
        :param data:    Das zu versendende Dictionary.
        """
        try:
            key = str(data.get("LocoAddress", "unknown")).encode("utf-8")
            value = json.dumps(data).encode("utf-8")

            self.producer.produce(
                topic = topic,
                key = key,
                value = value,
                callback = delivery_report
            )

        except Exception as e:
            logger.error(f"Kafka Fehler beim Senden: {e}")


    def poll(self):
        self.producer.poll(0)


    def flush(self):
        self.producer.flush()


async def kafka_maintenance_task(kafka_service):
    """
    Hintergrund-Task zur regelmäßigen Ausführung von Kafka-Callbacks.
    Da der Producer nicht asynchron arbeitet, müssen Callbacks explizit via poll() abgeholt werden.
    Diese Schleife stellt sicher, dass dies regelmäßig passiert, ohne den asynchronen Main-Loop zu blockieren.

    :param kafka_service: Eine Instanz der Z21Producer-Klasse.
    """
    while True:
        kafka_service.poll()
        await asyncio.sleep(0.1)