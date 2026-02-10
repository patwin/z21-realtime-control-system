# Befehle um Topics zu erstellen:
## z21.telemetry:
```docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --create --topic z21.telemetry --partitions 1 --replication-factor 1 --bootstrap-server kafka:29092```

## z21.status:
```docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --create --topic z21.status --partitions 1 --replication-factor 1 --bootstrap-server kafka:29092```

## z21.commands:
```docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --create --topic z21.commands --partitions 1 --replication-factor 1 --bootstrap-server kafka:29092```

## z21.functions:
```docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --create --topic z21.functions --partitions 1 --replication-factor 1 --bootstrap-server kafka:29092```

# InfluxDB Token erstellen:
```docker exec -it influxdb influxdb3 create token --admin```  