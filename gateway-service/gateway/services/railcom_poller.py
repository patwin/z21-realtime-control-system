import asyncio
import logging


from gateway.core.config import (
    LOCO_ADDRESSES,
    Z21_IP,
    Z21_PORT,
    POLL_INTERVAL
)

from gateway.protocol.z21_protocol import lan_railcom_getdata


logger = logging.getLogger(__name__)

async def start_railcom_polling(sock):
    logger.info(f"RailCom Poller gestartet für Lokomotiven: {LOCO_ADDRESSES}")

    while True:
        try:
            for loco in LOCO_ADDRESSES:
                msg = lan_railcom_getdata(loco)

                if msg:
                    logger.info(f"Sende RailCom-Paket {msg} an : {Z21_IP}:{Z21_PORT}")
                    sock.sendto(msg, (Z21_IP, Z21_PORT))

                await asyncio.sleep(POLL_INTERVAL)

        except Exception as e:
            logger.info(f"Fehler beim RailCom Polling: {e}")
            await asyncio.sleep(0.1)