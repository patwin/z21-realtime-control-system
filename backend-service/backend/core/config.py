import os

# KAFKA
KAFKA_BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "127.0.0.1:9092")
KAFKA_TELEMETRY_TOPIC = os.environ.get("KAFKA_TELEMETRY_TOPIC", "z21.telemetry")
KAFKA_STATUS_TOPIC = os.environ.get("KAFKA_STATUS_TOPIC", "z21.status")
KAFKA_COMMAND_TOPIC = os.environ.get("KAFKA_COMMAND_TOPIC", "z21.commands")
KAFKA_FUNCTION_TOPIC = os.environ.get("KAFKA_FUNCTION_TOPIC", "z21.functions")