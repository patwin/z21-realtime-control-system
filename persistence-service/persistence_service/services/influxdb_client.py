import logging

from persistence_service.core.config import TOKEN, DATABASE, TABLE, INFLUXDB_HOST

from influxdb_client_3 import (
    Point,
    InfluxDBClient3,
    WriteOptions,
    write_client_options,
    InfluxDBError,
)

from reactivex.scheduler import ThreadPoolScheduler


logger = logging.getLogger(__name__)


def success_callback(self, data: str):
    """ Callback für erfolgreich in die Datenbank geschriebene Batches. """
    logger.info(f"Daten erfolgreich gespeichert: {data}")

def error_callback(self, data: str, exception: InfluxDBError):
    """ Callback für fehlgeschlagene Schreibvorgänge. """
    logger.error(f"InfluxDB ERROR beim Schreiben der Daten: {data}, exception: {exception}")

def retry_callback(self, data: str, exception: InfluxDBError):
    """ Callback für Schreibvorgänge, die aufgrund temporärer Fehler (z.B. Verbindungsabbruch) wiederholt werden. """
    logger.error(f"InfluxDB RETRY ERROR beim Schreiben der Daten: {data}, exception: {exception}")


class InfluxDBClient():
    """
    Kapselt den InfluxDB Client. Nimmt dekodierte Telemetriedaten entgegen, wandelt sie in die Point-Struktur um
    und schreibt sie in InfluxDB.
    """

    def __init__(self):
        """
        Initialisiert den InfluxDB Client.
        """

        self.write_options = WriteOptions(
            batch_size=10000,
            flush_interval=1000,
            write_scheduler=ThreadPoolScheduler(max_workers=16),
        )

        self.wco = write_client_options(
            success_callback=success_callback,
            error_callback=error_callback,
            retry_callback=retry_callback,
            write_options=self.write_options,
        )

        self.client = InfluxDBClient3(
            host=INFLUXDB_HOST,
            database=DATABASE,
            token=TOKEN,
            write_client_options=self.wco,
            enable_gzip=True,
        )


    def write(self, data: any):
        """
        Wandelt die Telemetriedaten in eine Point-Struktur um und schreibt sie in InfluxDB.

        :param data:    Die zu speichernden Telemetriedaten.
        """
        try:
            point = (Point(TABLE)
                     .time(int(data["Timestamp_Recorded"]))
                     .tag("LocoAddress", data["LocoAddress"])
                     .field("ReceiveCounter", data["ReceiveCounter"])
                     .field("ErrorCounter", data["ErrorCounter"])
                     .field("Speed", data["Speed"])
                     .field("Options", data["Options"])
                     .field("QoS", data["QoS"])
                     )

            self.client.write(record=point, write_precision="ns")
        except Exception as e:
            logger.error(f"Fehler beim Schreiben in InfluxDB: {e}")


    def close(self):
        """
        Beendet den Client sauber und stellt sicher, dass alle noch im Puffer befindlichen Batches gespeichert werden.
        """
        self.client.close()
