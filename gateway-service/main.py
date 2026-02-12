import asyncio
import socket
import logging
import sys


from gateway.core.config import *
from gateway.services.railcom_poller import start_railcom_polling
from gateway.services.udp_listener import start_udp_listener
from gateway.services.kafka_producer import Z21Producer, kafka_maintenance_task


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s.%(msecs)03d - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger()
logger.info("Gateway-Service gestartet")

async def main():
    logger.info(f"Starte Z21-Gateway für {Z21_IP}:{Z21_PORT}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("", LOCAL_UDP_PORT))
    sock.setblocking(False)
    logger.info(f"UDP Socket gebunden an Port {LOCAL_UDP_PORT}")


    producer = Z21Producer()


    try:
        await asyncio.gather(
            start_udp_listener(sock, producer),
            start_railcom_polling(sock),
            kafka_maintenance_task(producer)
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