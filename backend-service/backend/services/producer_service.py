import json
import logging
import asyncio


from confluent_kafka import Producer
from backend.core.config import KAFKA_BOOTSTRAP, KAFKA_COMMAND_TOPIC, KAFKA_FUNCTION_TOPIC


logger = logging.getLogger(__name__)


class BackendProducer:
    """
    Producer für das Backend.
    Nimmt Steuerungs- unf Funktionsbefehle entgegen und sendet diese an die entsprechenden
    Topics zur weiteren Verarbeitung.
    """

    def __init__(self, client_id: str):
        """
        Initialisiert den Producer.
        """
        self.producer = Producer({
            "bootstrap.servers": KAFKA_BOOTSTRAP,
            "client.id": client_id,
            "linger.ms": 0,
            "acks": "1",
        })

        logger.info(f"Verbinde Producer {self} mit Kafka: {KAFKA_BOOTSTRAP}")


    async def produce_message(self, data: dict):
        """
        Analysiert eingehende Nachrichten aus dem Frontend und verteilt diese auf die korrekten Topics.

        :param data:    Das vom WebSocket empfangene JSON-Payload.
        """
        msg_type = data.get("Type")
        payload =data.get("Payload")

        if not msg_type:
            logger.error(f"Fehler im Producer. Kein gültiges Paket erhalten: {data}")


        topic = None

        if msg_type == "LAN_X_SET_LOCO_DRIVE":
            topic = KAFKA_COMMAND_TOPIC
        elif msg_type == "LAN_X_SET_LOCO_FUNCTION":
            topic = KAFKA_FUNCTION_TOPIC

        if topic and payload:
            try:
                value = json.dumps(payload).encode("utf-8")

                self.producer.produce(topic, value)
                self.producer.poll(0)

            except Exception as e:
                logger.error(f"Fehler im Producer: {e}")


    async def close(self):
        """
        Flusht alle noch im Zwischenspeicher befindlichen Nachrichten an Kafka bevor der Producer beendet wird.
        :return:
        """
        logger.info("Flushe Prodcuer...")
        await asyncio.to_thread(self.producer.flush)


global_producer = None


def init_producer():
    """
    Initialisiert den globalen Procuder (Singleton).
    """
    global global_producer
    global_producer = BackendProducer(client_id = "backend-service-client")
    logger.info("Globaler Producer initiatlisiert")


def get_producer():
    """
    Gibt die Singleton-Instanz des Producers zurück.
    """
    return global_producer