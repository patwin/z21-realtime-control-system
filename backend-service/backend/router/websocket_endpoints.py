import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.services.connection_manager import manager_telemetry, manager_control
from backend.services.producer_service import get_producer

router = APIRouter()

logger = logging.getLogger(__name__)


@router.websocket("/ws/telemetry")
async def ws_telemetry(websocket: WebSocket):
    await manager_telemetry.connect(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager_telemetry.disconnect(websocket)


@router.websocket("/ws/control")
async def ws_control(websocket: WebSocket):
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