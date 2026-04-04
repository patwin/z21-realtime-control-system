import logging


from typing import List, Any
from fastapi import WebSocket


logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Verwaltet WebSocket-Verbindungen für das Backend.
    Zuständig für das Verbinden, Trennen und Senden (Broadcasting) von Nachrichten
    an alle aktiven Clients.
    """

    def __init__(self):
        """
        Initialisiert den Manager mit einer leeren Verbindungsliste und einem leeren Cache.
        """
        self.active_connections: List[WebSocket] = []
        self.last_state: Any = None


    async def connect(self, websocket: WebSocket):
        """
        Akzeptiert neue WebSocket-Verbindungen und führt eine initiale Zustandssychronisation durch.

        :param websocket:   Die eingehende WebSocket-Verbindung.
        """
        await websocket.accept()
        self.active_connections.append(websocket)

        logger.info(f"Client {websocket} verbunden. Total: {len(self.active_connections)}")

        if self.last_state is not None:
            try:
                await websocket.send_json(self.last_state)
            except Exception as e:
                logger.error(f"Fehler beim Senden des initialen Caches an {websocket}: {e}")


    def disconnect(self, websocket: WebSocket):
        """
        Entfernt einen Client sauber aus der aktiven Liste, z.B. wenn der Nutzer die Seite schließt oder die Verbindung abbricht.

        :param websocket:   Die zu trennende WebSocket-Verbindung.
        """
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"Client {websocket} Verbindung geschlossen.")


    async def broadcast(self, message: str):
        """
        Sendet eine JSON-Nachricht an alle verbundenen Clients und aktualsiert den globalen State-Cache.

        :param message: Das zu sendende Payload.
        """
        self.last_state = message

        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Fehler beim broadcasten der Daten: {message}: {e}")
                pass

# Singleton-Instanzen der Manager für die unterschiedlichen Datenströme.
manager_telemetry = ConnectionManager()
manager_control = ConnectionManager()