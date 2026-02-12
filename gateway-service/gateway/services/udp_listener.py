import asyncio
import logging


from gateway.core.config import Z21_IP, Z21_PORT, KAFKA_TELEMETRY_TOPIC, KAFKA_STATUS_TOPIC
from gateway.protocol.z21_protocol import lan_set_broadcastflags, decode_package


logger = logging.getLogger(__name__)


async def start_udp_listener(sock, producer):
    loop = asyncio.get_event_loop()

    logger.info(f"Sende Broadcast-Request an Z21-Zentrale: {Z21_IP}:{Z21_PORT}")

    try:
        msg = lan_set_broadcastflags()
        if msg:
            sock.sendto(msg, (Z21_IP, Z21_PORT))
    except Exception as e:
        logger.error(f"Fehler: Broadcast Flag konnte nicht gesetzt werden: {e}")

    logger.info(f"UDP Listener bereit.")

    while True:
        try:
            data, _ = await loop.sock_recvfrom(sock, 1024)
            decoded = decode_package(data)

            if not decoded:
                continue

            if decoded["Type"] == "LAN_RAILCOM_DATACHANGED":
                producer.send(KAFKA_TELEMETRY_TOPIC, decoded)
            elif decoded["Type"] == "LAN_X_LOCO_INFO":
                producer.send(KAFKA_STATUS_TOPIC, decoded)
        except Exception as e:
            logger.error(f"Fehler im UDP Listener Loop: {e}")
            await asyncio.sleep(0.1)