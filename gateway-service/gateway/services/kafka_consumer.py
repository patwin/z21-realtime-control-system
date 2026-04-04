import socket
import json
import logging

from confluent_kafka.aio import AIOConsumer
from gateway.core.config import *
from gateway.protocol.z21_protocol import lan_x_set_loco_drive, lan_x_set_loco_function


logger = logging.getLogger(__name__)


class Z21Consumer:
    """
    Asynchroner Consumer, der Steuer- oder Funktionsbefehle aus definierten Topics ausliest und diese über eine
    übergebene Callback-Funktion an die Z21-Zentrale weiterleitet.
    """

    def __init__(self, topic: str, group_id: str, callback):
        """
        Initialisiert den Consumer für ein spezifischen Topic.

        :param topic:       Das zu abonnierende Topic (z.B. z21.commands)
        :param group_id:    Group ID für das Offset-Tracking
        :param callback:    Handler-Funktion zur Umwandlung der JSON-Payloads in Z21-Bytepakete
        """
        self.topic = topic
        self.callback = callback
        self.group_id = group_id

        logger.info(f"Consumer {self} abonniert {topic} von: {KAFKA_BOOTSTRAP}")


    async def start_consumer(self, sock: socket.socket):
        """
        Startet die asynchrone Schleife zum Empfang neuer Kafka-Nachrichten.
        Eingehende Nachrichten werden dekodiert und direkt über das Socket gesendet.

        :param sock:    Initialisierter asynchroner UDP-Socket für die Z21-Kommunikation
        """
        logger.info(f"Starte Consumer {self} für {self.topic}...")

        consumer = AIOConsumer({
            "bootstrap.servers": KAFKA_BOOTSTRAP,
            "group.id": self.group_id,
            "auto.offset.reset": "latest",  # Veraltete Befehle werden ignoriert (z.B. nach Neustart), nur aktuelle ausführen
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
    Übersetzt eingehende Fahrbefehle in ein Z21-Paket (LAN_X_SET_LOCO_DRIVE).

    :param data:    Dictionary mit den Fahrbefehlen
    :return:        Das generierte UDP-Bytepaket oder None im Fehlerfall.
    """

    try:
        return lan_x_set_loco_drive(
            loco_address = int(data["LocoAddress"]),
            step = int(data["Step"]),
            direction = str(data["Direction"]),
            emergency_stop = bool(data["EmergencyStop"]),
        )
    except Exception as e:
        logger.error(f"Fehler beim entpacken aus Topic z21.controls: {e}")
        return None


def handle_function_message(data: dict) -> bytes | None:
    """
    Übersetzt eingehende Funktionsbefehle in ein Z21-Paket (LAN_X_SET_LOCO_FUNCTION).

    :param data:    Dictionary mit den Funktionsparametern
    :return:        Das generierte UDP-Bytepaket oder None im Fehlerfall.
    """

    try:
        return lan_x_set_loco_function(
            loco_address = int(data["LocoAddress"]),
            function_index = int(data["FunctionIndex"]),
            switch_type = str(data["SwitchType"]),
        )
    except Exception as e:
        logger.error(f"Fehler beim entpacken aus Topic z21.functions: {e}")
        return None