import asyncio
import logging
import sys
import uvicorn


from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.core.config import KAFKA_TELEMETRY_TOPIC, KAFKA_STATUS_TOPIC
from backend.router.websocket_endpoints import router as ws_router
from backend.services.connection_manager import manager_telemetry, manager_control
from backend.services.consumer_service import BackendConsumer
from backend.services.producer_service import init_producer


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s.%(msecs)03d - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger("main")
logger.info("Backend-Service gestartet")


@asynccontextmanager
async def lifespan(FastAPI):
    """
    Verwaltet den Lebenszyklus des Backends.
    Initialisiert geteilte Ressourcen (z.B. Producer) und startet asynchrone Hintergrund-Tasks,
    bevor der WebServer Anfragen entgegennimmt.
    """
    logger.info("LIFESPAN: Initialisiere Ressourcen...")

    init_producer()

    telemetry_consumer = BackendConsumer(
        topic=KAFKA_TELEMETRY_TOPIC,
        group_id="telemetry_consumer",
        manager=manager_telemetry,
    )

    status_consumer = BackendConsumer(
        topic=KAFKA_STATUS_TOPIC,
        group_id="status_consumer",
        manager=manager_control,
    )

    asyncio.create_task(telemetry_consumer.start_consumer())
    asyncio.create_task(status_consumer.start_consumer())

    logger.info("LIFESPAN: Startup komplett. App läuft")

    yield

    logger.info("LIFESPAN: Fahre Ressourcen herunter...")

    logger.info("LIFESPAN: Shutdown komplett...")


app = FastAPI(lifespan=lifespan)

app.include_router(ws_router)

for route in app.routes:
    print(f"Pfad {route.path} -> Name: {route.name}")
    print("-----------------------\n")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)