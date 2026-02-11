import struct
import time


def lan_railcom_getdata(loco_address: int) -> bytes:
    """
    Erstellt das LAN_RAILCOM_GETDATA Paket zur Anforderung von RailCom-Daten.

    Diese Funktion wird verwendet, um explizit die aktuellen RailCom-Daten einer bestimmten Lokadresse
    von der Z21 abzufragen

    Struktur der Anforderung (Byte Offset):
        0-1:    DataLen = 0x07 0x00 (uint16, Little Endian)
        2-3:    Header  = 0x89 0x00 (uint16)
        4:      Typ     = 0x01 (uint8)
        5-6:    LocoAddress (uint16, Little Endian)

    :param loco_address: Die Adresse der Lokomotive
    :return:             Das fertig formartierte Byte-Paket für die Z21
    """

    return struct.pack(
        "<HHBH",
        0x0007,
        0x0089,
        0x01,
        loco_address,
    )


def railcom_datachanged(data:bytes) -> dict | None:
    """
        Dekodiert die LAN_RAILCOM_DATACHANGED Antwort der Z21.

        Struktur der RailCom-Daten (Byte Offset):
            0-1:    Datenlänge 0x11 0x00 (uint16, Little Endian)
            2-3:    Header = 0x88 0x00 (uint16)
            4-5:    Lokadresse (uint16)
            6-9:    ReceiverCounter - Empfangszähler in Z21 (uint32)
            10-11:  ErrorCounter - Empfangsfehlerzähler in Z21 (uint16)
            12:     reserviert (uint8)
            13:     Options - Flags/Optionen (uint8)
            14:     Geschwindigkeit (uint8)
            15:     QoS - Quality-of-Service (uint8)

        :param data:    Antwortdatenpaket (bytes), wie von der Z21 empfangen
        :return:        dict mit dekodierten RailCom-Daten oder None bei ungültigen Paket:
            {
                "LocoAddress"        :  Lokadresse (int),
                "ReceiveCounter"     :  Zähler empfangener RailCom-Pakete (int),
                "ErrorCounter"       :  Zähler fehlerhafter Pakete (int),
                "Options"            :  Options/Flags (int),
                "Speed"              :  Geschwindigkeit (int),
                "QoS"                :  Datenqualität (int),
                "Raw"                :  Rohdaten als Hex-String (str),
                "Timestamp_Recorded" :  Zeitstempel der Erfassung des Pakets (für die End-to-End-Latenzmessung
            }
        """

    if len(data) < 0x11:
        print("Antwort zu kurz!")
        return None


    # Dekodierung der RailCom-Daten ab Offset 4
    loco_addr, = struct.unpack_from("<H", data, 4)
    recv_counter, = struct.unpack_from("<I", data, 6)
    err_counter, = struct.unpack_from("<H", data, 10)
    reserved = data[12]
    options = data[13]
    speed = data[14]
    qos = data[15]

    return {
        "Type": "LAN_RAILCOM_DATACHANGED",
        "LocoAddress": loco_addr,
        "ReceiveCounter": recv_counter,
        "ErrorCounter": err_counter,
        "Options": options,
        "Speed": speed,
        "QoS": qos,
        "Timestamp_Recorded": time.time_ns()
    }