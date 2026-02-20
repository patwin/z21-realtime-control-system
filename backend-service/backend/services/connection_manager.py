import logging


from typing import List
from fastapi import WebSocket


logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []


    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

        logger.info(f"Client {websocket} verbunden. Total: {len(self.active_connections)}")


    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"Client {websocket} Verbindung geschlossen.")


    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Fehler beim broadcasten der Daten: {message}: {e}")
                pass


manager_telemetry = ConnectionManager()
manager_control = ConnectionManager()