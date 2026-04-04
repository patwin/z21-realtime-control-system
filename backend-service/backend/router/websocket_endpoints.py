import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.services.connection_manager import manager_telemetry, manager_control
from backend.services.producer_service import get_producer

router = APIRouter()

logger = logging.getLogger(__name__)


@router.websocket("/ws/telemetry")
async def ws_telemetry(websocket: WebSocket):
    """
    WebSocket-Endpunkt für die Telemetriedaten.
    Clients verbinden sich hier, um Updates (Geschwindigkeit, QoS) der Lokomotive
    für das Dashboard zu erhalten.
    """
    await manager_telemetry.connect(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager_telemetry.disconnect(websocket)


@router.websocket("/ws/control")
async def ws_control(websocket: WebSocket):
    """
    WebSocket-Endpunkt für das Senden von Status-Updates und nimmt Steuerungs- und Funktionsbefehle von den Clients als
    JSON entgegen und sendet sie mit Hilfe des Producer zur weiteren Verarbeitung an die entsprechenden Topics.
    """
    await manager_control.connect(websocket)

    try:
        while True:
            data = await websocket.receive_json()
            logger.info(f"DEBUG ROUTER: Nachricht empfangen: {data}")
            producer = get_producer()

            if producer:
                await producer.produce_message(data)
            else:
                logger.error("Producer nicht gefunden!")

    except WebSocketDisconnect:
            manager_control.disconnect(websocket)