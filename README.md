# Bidirektionale Echtzeit-Steuerung in IIoT-Umgebungen:
## Konzeption und Implementierung einer ereignisgesteuerten Microservice-Architektur am Beispiel einer digitalen Modellbahn

> ### Zusammenfassung
> Dieses Repository enthält den Quellcode und die Infrastruktur-Konfiguration für die im Rahmen einer Bachelorarbeit entwickelten Plattform.
> Das System löst das bestehende Datenverlust-Problem aus der vorangegangenen Projektarbeit und transformiert diese unidirektionale Datenpipeline in eine
> latenzarme, bidirektionale Steuerungsplattform.
> 
> Als praxisnahes Forschungsobjekt dient eine digitale Modellbahnanlage, die in ihrer Funktionsweise starke Parallelen
> zu industriellen IoT-Umgebungen aufweist.

## Architektur und Technologien
Die Plattform basiert auf einer ereignisgesteuerten Microservice-Architektur, die eine Entkopplung der Dienste und eine hohe
Skalierbarkeit gewährleistet.

| Komponente                     | Technologie         |
|:-------------------------------|---------------------|
| **Message Broker**             | Apache Kafka        |
| **Datenbank**                  | InfluxDB            |
| **Gateway/Persistenz-Service** | Python              |
| **Backend**                    | FastAPI             |
| **Frontend**                   | Angular             |
| **Steuerungszentrale**         | Z21 Digitalzentrale |

## Installationsanleitung
### Schritt 1: Infrastruktur starten
1. Öffnen Sie ein Terminal
2. Navigieren Sie im Terminal in den Projektordner
3. Starten Sie Apache Kafka und InfluxDB mit den folgenden Befehlen:

    ``docker compose up -d --build kafka``  
    ``docker compose up -d --build influxdb``  
4. Überprüfen Sie, ob beide Container erfolgreich gestartet wurden:

    ``docker ps``

### Schritt 2: Kafka-Topics einrichten und InfluxDB-Token erzeugen
1. Führen Sie die folgenden Befehle im Terminal aus, um die vier benötigten Topics in Kafka zu erstellen:
   1. Topic: z21.telemetry:
   
        ``docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --create --topic z21.telemetry --partitions 1 --replication-factor 1 --bootstrap-server kafka:29092``
   1. Topic: z21.status:
      
        ``docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --create --topic z21.status --partitions 1 --replication-factor 1 --bootstrap-server kafka:29092``
   1. Topic: z21.commands:
   
        ``docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --create --topic z21.commands --partitions 1 --replication-factor 1 --bootstrap-server kafka:29092``
   1. Topic z21.functions:
   
        ``docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --create --topic z21.functions --partitions 1 --replication-factor 1 --bootstrap-server kafka:29092``
2. Führen Sie den folgenden Befehl im Terminal aus um das InfluxDB-Token zu erstellen und bewahren Sie das erzeugte Token gut auf:

    ``docker exec -it influxdb influxdb3 create token --admin``

### Schritt 3: Konfigurationen anpassen
1. Entfernen Sie bei allen .env.example die Endung .example
2. Überprüfen Sie ob in der .env-Datei des Gateways die IP mit der Ihrer Z21-Zentrale übereinstimmt und passen Sie diese gegebenenfalls an.
3. Fügen Sie das erstellte InfluxDB-Token in der .env-Datei des Persistenz-Services an der entsprechende Stelle ein:

    ``TOKEN=###INFLUXDB-TOKEN EINFUEGEN###``

### Schritt 4: Inbetriebnahme
1. Setzen Sie eine Lokomotive mit der Adresse 3 auf die Schienen.
2. Starten Sie die verbleibenden Services:

   2. Persistence-Service:
   
   ``docker compose up -d --build persistence-service``

   3. Backend-Service:

    ``docker compose up -d --build backend-service``
   
   5. Frontend-Service:

    ``docker compose up -d --build frontend-service``

   5. Gateway-Service:

    ``docker compose up -d --build gateway-service``

Sobald alle Service erfolgreich gestartet wurden, öffnen Sie das Frontend über http://localhost:4200/. 
Nun sollte die Lokomotive über die Weboberfläche gesteuert werden können und die Telemetriedaten angezeigt sowie in InfluxDB gespeichert werden.

## Lizenz und Zitation
Der Quellcode steht unter der **MIT-Lizenz** zur Verfügung (siehe `LICENSE`-Datei).

Falls Sie dieses Projekt als Grundlage für weitere akademische Arbeiten nutzen wollen, verwenden Sie bitte die bereitgestellte `CITATION.cff` zur korrekten Quellenangabe.
