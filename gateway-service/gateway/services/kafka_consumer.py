import socket
import json
import logging

from confluent_kafka.aio import AIOConsumer
from gateway.core.config import *
from gateway.protocol.z21_protocol import lan_x_set_loco_drive, lan_x_set_loco_function


logger = logging.getLogger(__name__)


class Z21Consumer:
    def __init__(self, topic: str, group_id: str, callback):
        """
        :param topic: Kafka Topic (z.B. z21.control)
        :param group_id: Unique Group ID
        :param callback: Funktion, die aufgerufen wird
        """

        self.topic = topic
        self.callback = callback
        self.group_id = group_id

        logger.info(f"Consumer {self} abbonniert {topic} von: {KAFKA_BOOTSTRAP}")


    async def start_consumer(self, sock: socket.socket):
        logger.info(f"Starte Consumer {self} für {self.topic}...")

        consumer = AIOConsumer({
            'bootstrap.servers': KAFKA_BOOTSTRAP,
            'group.id': self.group_id,
            'auto.offset.reset': 'latest',
            'fetch.wait.max.ms': 5,
            'fetch.min.bytes': 1,
        })

        await consumer.subscribe([self.topic])

        try:
            while True:
                msg = await consumer.poll(0.01)

                if msg is None:
                    continue

                if msg.error():
                    logger.error(f"Kafka Fehler für {self}: {msg.error()}")
                    continue

                try:
                    data = json.loads(msg.value().decode("utf-8"))

                    udp_package = self.callback(data)

                    if udp_package:
                        logger.info(f"Sende UDP-Paket: {udp_package} aus Topic: {self.topic} an Z21-Zentrale: {Z21_IP}: {Z21_PORT}")
                        sock.sendto(udp_package, (Z21_IP, Z21_PORT))
                except Exception as e:
                    logger.error(f"Fehler bei Consumer {self}: {e}")
        finally:
            await consumer.unsubscribe()
            await consumer.close()


def handle_control_message(data: dict) -> bytes | None:
    """
    Verarbeitet Nachrichten von z21.controls

    :param data:
    :return:
    """

    try:
        return lan_x_set_loco_drive(
            loco_address = int(data["loco_address"]),
            gear = int(data["gear"]),
            direction = str(data["direction"]),
            emergency_stop = bool(data["emergency_stop"]),
        )
    except Exception as e:
        logger.error(f"Fehler beim entpacken aus Topic z21.controls: {e}")
        return None


def handle_function_message(data: dict) -> bytes | None:
    """
    Verarbeitet Nachrichten von z21.functions

    :param data:
    :return:
    """

    try:
        return lan_x_set_loco_function(
            loco_address = int(data["loco_address"]),
            function_index = int(data["function_index"]),
            switch_type = str(data["switch_type"]),
        )
    except Exception as e:
        logger.error(f"Fehler beim entpacken aus Topic z21.functions: {e}")
        return None