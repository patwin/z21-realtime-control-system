import json
import asyncio
import logging

from confluent_kafka import Producer

from gateway.core.config import KAFKA_BOOTSTRAP


logger = logging.getLogger(__name__)


def delivery_report(err, msg):
    if err is not None:
        logger.error(f"Fehler beim Senden der Nachricht an: {msg.topic} [{msg.partition}]: {msg}: {err}")
    else:
        logger.info(f"Erfolgreich Nachricht ["
                    f"timestamp = {msg.timestamp()} "
                    f"key = {msg.key().decode('utf-8')} "
                    f"value = {msg.value().decode('utf-8')}] "
                    f"an {msg.topic()} [{msg.partition()}] gesendet.")


class Z21Producer:
    def __init__(self):
        conf = {
            "bootstrap.servers": KAFKA_BOOTSTRAP,
            "client.id": "z21-gateway",
            "linger.ms": 0,
            "acks": "1",
        }

        logger.info(f"Verbinde zu Kafka: {KAFKA_BOOTSTRAP}")
        self.producer = Producer(conf)


    def send(self, topic: str, data: dict):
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
    while True:
        kafka_service.poll()
        await asyncio.sleep(0.1)