import os

# KAFKA CONFIG
KAFKA_BOOTSTRAP = os.getenv('KAFKA_BOOTSTRAP', 'localhost:9092')
KAFKA_TELEMETRY_TOPIC = os.getenv('KAFKA_TELEMETRY_TOPIC', 'z21.telemetry')

# INFLUXDB CONFIG
INFLUXDB_HOST = os.getenv('INFLUXDB_HOST', 'http://localhost:8181')
DATABASE = os.getenv('DATABASE', 'bachelor-thesis')
TABLE = os.getenv('TABLE', 'telemetry-test')
TOKEN = os.getenv('TOKEN', 'apiv3_wvbTyWiIrlc-_vO3nCA8LslUcc1fml19zI0Vu0CYR0pkOMpqJxgV-Rve59zYnlif_HD2KW-BjwdMTlEKmbgSXg')