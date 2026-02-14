import json
import time
import logging
import sys

from confluent_kafka import Producer
from gateway.core.config import KAFKA_BOOTSTRAP, KAFKA_COMMAND_TOPIC, KAFKA_FUNCTION_TOPIC


LOCO_ADDRESS = 3

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s.%(msecs)03d - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger()



def delivery_report(err, msg):
    if err is not None:
        logger.error(f"Fehler beim Senden der Nachricht: {msg}: {err}")
    else:
        logger.info(f"Erfolgreich Nachricht ["
              f"timestamp = {msg.timestamp()}, "
              f"key = {msg.key().decode("utf-8")}, "
              f"value = {msg.value().decode("utf-8")}, "
              f"an {msg.topic()} gesendet.")


def main():
    logger.info(f"Verbinde zu Kafka: {KAFKA_BOOTSTRAP}")

    producer = Producer({
        'bootstrap.servers': KAFKA_BOOTSTRAP,
        'client.id': "z21-test-command-function-producer",
        'linger.ms': 0
    })


    # 1. SOUND AN
    try:
        logger.info("\nSende: Sound AN")
        package = {
            "loco_address": LOCO_ADDRESS,
            "function_index": 1,
            "switch_type": "toggle"
        }

        logger.info(f"Paket: {json.dumps(package)}")

        producer.produce(
            topic = KAFKA_FUNCTION_TOPIC,
            key = str(LOCO_ADDRESS).encode("utf-8"),
            value = json.dumps(package).encode("utf-8"),
            callback = delivery_report,
        )
        producer.poll(0)

        logger.info(f"Starte Lokomotive...")
        time.sleep(20)
    except Exception as e:
        logger.error(f"Kafka Fehler beim 1. Test: {e}")


    # 2. LICHT AN
    try:
        logger.info("\nSende: Licht AN")
        package = {
            "loco_address": LOCO_ADDRESS,
            "function_index": 0,
            "switch_type": "toggle"
        }

        logger.info(f"Paket: {json.dumps(package)}")

        producer.produce(
            topic=KAFKA_FUNCTION_TOPIC,
            key=str(LOCO_ADDRESS).encode("utf-8"),
            value=json.dumps(package).encode("utf-8"),
            callback=delivery_report,
        )
        producer.poll(0)

        logger.info(f"Schalte Licht an...")
        time.sleep(5)
    except Exception as e:
        logger.error(f"Kafka Fehler beim 2. Test: {e}")


    # 3. FAHREN (Vorwärts, Stufe 50)
    try:
        logger.info("\nSende: Fahren Vorwärts (Stufe 50)")
        package = {
            "loco_address": LOCO_ADDRESS,
            "gear": 50,
            "direction": "forward",
            "emergency_stop": False,
        }

        logger.info(f"Paket: {json.dumps(package)}")

        producer.produce(
            topic=KAFKA_COMMAND_TOPIC,
            key=str(LOCO_ADDRESS).encode("utf-8"),
            value=json.dumps(package).encode("utf-8"),
            callback=delivery_report,
        )
        producer.poll(0)

        logger.info(f"...Fahre für 60 Sekunden...")
        time.sleep(60)
    except Exception as e:
        logger.error(f"Kafka Fehler beim 3. Test: {e}")


    # 4. FAHREN (Rückwärts, Stufe 100)
    try:
        logger.info("\nSende: Fahren Rückwärts (Stufe 100)")
        package = {
            "loco_address": LOCO_ADDRESS,
            "gear": 100,
            "direction": "backward",
            "emergency_stop": False,
        }

        logger.info(f"Paket: {json.dumps(package)}")

        producer.produce(
            topic=KAFKA_COMMAND_TOPIC,
            key=str(LOCO_ADDRESS).encode("utf-8"),
            value=json.dumps(package).encode("utf-8"),
            callback=delivery_report,
        )
        producer.poll(0)

        logger.info(f"...Fahre für 60 Sekunden...")
        time.sleep(60)
    except Exception as e:
        logger.error(f"Kafka Fehler beim 4. Test: {e}")


    # 5. ANHALTEN
    try:
        logger.info("\nSende: ANHALTEN")
        package = {
            "loco_address": LOCO_ADDRESS,
            "gear": 0,
            "direction": "backward",
            "emergency_stop": False,
        }

        logger.info(f"Paket: {json.dumps(package)}")

        producer.produce(
            topic=KAFKA_COMMAND_TOPIC,
            key=str(LOCO_ADDRESS).encode("utf-8"),
            value=json.dumps(package).encode("utf-8"),
            callback=delivery_report,
        )
        producer.poll(0)

        logger.info(f"...Halte an...")
        time.sleep(30)
    except Exception as e:
        logger.error(f"Kafka Fehler beim 5. Test: {e}")


    # 6. LICHT AUS
    try:
        logger.info("\nSende: Licht AUS")
        package = {
            "loco_address": LOCO_ADDRESS,
            "function_index": 0,
            "switch_type": "toggle"
        }

        logger.info(f"Paket: {json.dumps(package)}")

        producer.produce(
            topic=KAFKA_FUNCTION_TOPIC,
            key=str(LOCO_ADDRESS).encode("utf-8"),
            value=json.dumps(package).encode("utf-8"),
            callback=delivery_report,
        )
        producer.poll(0)

        logger.info(f"Schalte Licht aus...")
        time.sleep(5)
    except Exception as e:
        logger.error(f"Kafka Fehler beim 6. Test: {e}")


    # 7. SOUND AUS
    try:
        logger.info("\nSende: Sound AUS")
        package = {
            "loco_address": LOCO_ADDRESS,
            "function_index": 1,
            "switch_type": "toggle"
        }

        logger.info(f"Paket: {json.dumps(package)}")

        producer.produce(
            topic = KAFKA_FUNCTION_TOPIC,
            key = str(LOCO_ADDRESS).encode("utf-8"),
            value = json.dumps(package).encode("utf-8"),
            callback = delivery_report,
        )
        producer.poll(0)

        logger.info(f"Schalte Lokomotive aus...")
        time.sleep(20)
    except Exception as e:
        logger.error(f"Kafka Fehler beim 7. Test: {e}")

    logger.info("\nTest abgeschlossen...")

    producer.flush()


if __name__ == "__main__":
    main()