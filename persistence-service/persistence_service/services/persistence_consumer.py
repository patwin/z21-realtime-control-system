import logging
import json

from confluent_kafka import Consumer

from persistence_service.services.influxdb_client import InfluxDBClient
from persistence_service.core.config import KAFKA_BOOTSTRAP


logger = logging.getLogger(__name__)


class PersistenceConsumer():
    def __init__(self, topic: str, group_id: str):
        self.topic = topic
        self.group_id = group_id


    def start_consumer(self):
        consumer = Consumer({
            'bootstrap.servers': KAFKA_BOOTSTRAP,
            'group.id': self.group_id,
            'auto.offset.reset': 'earliest',
        })

        influxdb_client = InfluxDBClient()

        consumer.subscribe([self.topic])

        try:
            while True:
                msg = consumer.poll(1.0)

                if msg is None:
                    logger.warning(f"Warten auf Nachrichten...")
                elif msg.error():
                    logger.error(f"Kafka Consumer FEHLER: {msg.error()}")
                else:
                    logger.info(
                        "Schreibe Event von Topic {topic} in Batch: timestamp = {timestamp} key = {key:6} value = {value:12}".format(
                            topic=msg.topic(),
                            timestamp=msg.timestamp(),
                            key=msg.key().decode('utf-8'),
                            value=msg.value().decode('utf-8')
                        )
                    )

                    data = json.loads(msg.value().decode('utf-8'))

                    influxdb_client.write(data)
        except KeyboardInterrupt as e:
            logger.info(f"Persistence Consumer wird beendet: {e}")
        finally:
            consumer.close()
            influxdb_client.close()