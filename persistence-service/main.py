import logging
import sys

from persistence_service.core.config import KAFKA_TELEMETRY_TOPIC
from persistence_service.services.persistence_consumer import PersistenceConsumer


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger("main")
logger.info("Persistence-Service gestartet")


def main():
    """
    Einstiegspunkt des Persistenz-Microservices.
    Initialisiert den Consumer für Telemetriedaten und startet die Endlosschleife zur Datenverarbeitung.
    """

    consumer = PersistenceConsumer(topic=KAFKA_TELEMETRY_TOPIC, group_id="telemetry_persistence_group")
    consumer.start_consumer()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass