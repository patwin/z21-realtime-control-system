import asyncio
import socket
import logging
import sys


from gateway.core.config import *
from gateway.services.railcom_poller import start_railcom_polling
from gateway.services.udp_listener import start_udp_listener
from gateway.services.kafka_producer import Z21Producer, kafka_maintenance_task
from gateway.services.kafka_consumer import Z21Consumer, handle_control_message, handle_function_message

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s.%(msecs)03d - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger()
logger.info("Gateway-Service gestartet")

async def main():
    """
    Einstiegspunkt des Z21-Gateway-Microservices.
    Initialisiert den Netzwerk-Socket, Producer und Consumer und
    startet alls asynchronen Hintergrund-Tasks.
    :return:
    """
    logger.info(f"Starte Z21-Gateway für {Z21_IP}:{Z21_PORT}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("", LOCAL_UDP_PORT))

    # Der UDP-Socket muss auf non-blocking gesetzt werden.
    # Ein blockierender I/O-Aufruf würde ansonsten den gesamten
    # asynchronen Event-Loop einfrieren und das System lahmlegen
    sock.setblocking(False)
    logger.info(f"UDP Socket gebunden an Port {LOCAL_UDP_PORT}")


    producer = Z21Producer()

    control_consumer = Z21Consumer(
        topic = KAFKA_COMMAND_TOPIC,
        group_id = "gateway_control_group",
        callback = handle_control_message,
    )

    function_consumer = Z21Consumer(
        topic = KAFKA_FUNCTION_TOPIC,
        group_id = "gateway_function_group",
        callback = handle_function_message,
    )


    try:
        await asyncio.gather(
            start_udp_listener(sock, producer),
            start_railcom_polling(sock),
            kafka_maintenance_task(producer),
            control_consumer.start_consumer(sock),
            function_consumer.start_consumer(sock),
        )
    except asyncio.CancelledError:
        logger.info(f"Z21-Gateway wird beendet...")
    finally:
        logger.info("Aufräumen")
        sock.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass