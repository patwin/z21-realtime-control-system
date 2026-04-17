import struct
import time
import logging

logger = logging.getLogger(__name__)

def lan_set_broadcastflags() -> bytes:
    """
    Erstellt das UDP-Paket für LAN-SET-BROADCASTFLAGS (Z21-Protokoll).

    Struktur des Pakets (Little Endian):
        - DataLen (2 Bytes): 0x0008 (Gesamtlänge des Pakets)
        - Header (2 Bytes): 0x0050 (Befehlserkennung)
        - Data (4 Bytes): 0x00010000 (Broadcast für LAN_X_LOCO_INFO)

    :return: Das fertig formartierte Byte-Paket für die Z21
    """

    return struct.pack(
        "<HHI",
        0x0008,
        0x0050,
        0x00010000
    )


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
        logger.warning("Antwort zu kurz!")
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


def lan_x_loco_info(data: bytes) -> dict | None:
    """
    Dekodiert die LAN_X_LOCO_INFO Antwort der Z21.
    Diese Meldung enthält detaillierte Informationen über Fahrstufen, Fahrtrichtung und
    Funktionszustände einer Lokomotive.

    Struktur der Daten (Byte Offset):
        0-1:    Datenlänge (uint16, Little Endian)
        2-3:    Header = 0x40 0x00 (uint16)
        4:      X-Header = 0xEF
        5:      DB0: Adr_MSB (oberste 2 Bits ignorieren)
        6:      DB1: Adr_LSB
        7:      DB2: 000MBKKK (M=MM-Kennung, B=Besetzt, KKK=Fahrstufen-Modus)
        8:      DB3: RVVVVVVV (R=Richtung, V=Geschwindigkeit/Fahrstufe)
        9:      DB4: 0DSLFGHJ (Status F0, F4, F3, F2, F1 und Doppeltraktion)
        10:     DB5: Status F5-F12
        11:     DB6: Status F13-F20
        12:     DB7: Status F21-F28
        13:     DB8: Status F29-F31

    :param data: Antwortdatenpaket der Z21 (bytes)
    :return: dict mit dekodierten Lok-Informationen oder None bei zu kurzem Paket
    """

    if len(data) < 8:
        logger.warning("Antwort zu kurz!")
        return None

    db = data[5:]

    addr_msb = db[0]
    addr_lsb = db[1]

    # Laut Z21-Spezifikation müssen die oberste 2 Bits von DB0 ignoriert werden (0x3F Maske)
    loco_addr = ((addr_msb & 0x3F) << 8 | addr_lsb)

    mode_map = {0: 14, 2: 28, 4: 128}
    mode = mode_map.get(db[2] & 0x07, None)

    raw_step = db[3] & 0x7F

    # Bei 128 Fahrstufen verschiebt sich die Skala, da Wert 1 für den Emergency Stop reserviert ist
    if mode == 128:
        if raw_step <= 1:
            step = 0
        else:
            step = raw_step - 1
    else:
        step = raw_step

    functions = {}
    functions.update(decode_function_block(db[4], 1))
    functions.update(decode_function_block(db[5], 5))
    functions.update(decode_function_block(db[6], 13))
    functions.update(decode_function_block(db[7], 21))

    if len(db) >= 9:
        functions.update({
            f"F{29 + i}": bool(db[8] & (i << i))
            for i in range(3)
        })

    return {
        "Type": "LAN_X_LOCO_INFO",
        "LocoAddress": loco_addr,
        "Direction": "forward" if db[3] & 0x80 else "backward",
        "Step": step,
        "Mode": mode,
        "Busy": bool(db[2] & 0x08),
        "Light": bool(db[4] & 0x10),
        "Functions": functions,
        "Timestamp_Recorded": time.time_ns(),
    }


def lan_x_set_loco_drive(loco_address: int, step: int, direction: str, mode: int = 128, emergency_stop: bool = False) -> bytes:
    """
    Erstellt das UDP-Paket für 4.2 LAN_X_SET_LOCO_DRIVE

    :param loco_address     Adresse der Lok
    :param step:            Fahrstufe (0 = Stop)
                                Bei 128 Stufen: 1..126
                                Bei 14/28 Stufen: 1..14 bzw 1..28
    :param direction:       "forward" oder "backward"
    :param mode:            128 (Default)
    :param emergency_stop:  False (Default). Wenn True, wird die Lok SOFORT gestoppt (E-Stop)

    :return: Das fertig formartierte Byte-Paket für die Z21
    """

    if mode == 14: db0 = 0x10
    elif mode == 28: db0 = 0x12
    else: db0 = 0x13

    addr_msb = (loco_address >> 8) & 0xFF
    addr_lsb = (loco_address & 0xFF)

    # Z21 Protokoll erfordert das Setzen der zwei höchsten Bits (0xC0 Maske), wenn die Adresse >=128 ist
    if loco_address >= 128: addr_msb |= 0xC0

    r_bit = 0x80 if direction == "forward" else 0x00

    if emergency_stop: v_bits = 0x01
    elif step == 0: v_bits = 0x00
    else:
        if mode == 128:
            v_bits = step + 1

            if v_bits < 2:
                v_bits = 2
        else:
            v_bits = step & 0x7F

    db3 = r_bit | v_bits

    payload_bytes = [
        0xE4,
        db0,
        addr_msb,
        addr_lsb,
        db3
    ]
    xor_byte = 0

    # XOR-Prüfsumme über das gesamte Paket berechnen
    for byte in payload_bytes:
        xor_byte ^= byte

    return struct.pack(
        "<HHBBBBBB",
        0x000A, 0x0040,
        0xE4,
        db0, addr_msb, addr_lsb, db3, xor_byte
    )


def lan_x_set_loco_function(loco_address: int, function_index: int, switch_type: str) -> bytes:
    """
    Erstellt das UDP-Paket für 4.3.1 LAN_X_SET_LOCO_FUNCTION

    :param loco_address:    Adresse der Lok (z.B. 3)
    :param function_index:  0=Licht (F0), 1=F1 etc.
    :param switch_type:     "off", "on", "toggle"

    :return: Das fertig formartierte Byte-Paket für die Z21
    """

    db0 = 0xF8

    addr_msb = (loco_address >> 8) & 0xFF
    addr_lsb = (loco_address & 0xFF)

    # Z21 Protokoll erfordert das Setzen der zwei höchsten Bits (0xC0 Maske), wenn die Adresse >=128 ist
    if loco_address >= 128: addr_msb |= 0xC0

    type_map = {"off": 0, "on": 1, "toggle": 2}
    tt = type_map.get(switch_type, 2)

    db3 = (tt << 6) | (function_index & 0x3F)

    payload_bytes = [
        0xE4,
        db0,
        addr_msb,
        addr_lsb,
        db3
    ]

    xor_byte = 0

    # XOR-Prüfsumme über das gesamte Paket berechnen
    for byte in payload_bytes:
        xor_byte ^= byte

    return struct.pack(
        "<HHBBBBBB",
        0x000A, 0x0040,
        0xE4,
        db0, addr_msb, addr_lsb, db3, xor_byte
    )


def decode_function_block(byte, start_fn):
    """
    Wandelt ein Byte über Bitmaskierung in ein Dictionary von Funktionszuständen um.
    """
    return {
        f"F{start_fn + i}": bool(byte & (1 << i))
        for i in range (8)
    }


def decode_package(data: bytes) -> dict | None:
    """
    Analysiert das Header-Byte eines empfangenen Z21-Pakets und delegiert das Decoding an die zuständige Funktion.

    :param data:    Das rohe UDP-Paket der Z21
    :return:        Dictionary mit den dekodierten Werten oder None bei einem ungültigen Format
    """
    if len(data) < 4:
        return None

    header, = struct.unpack_from("<H", data, 2)

    if header == 0x88:
        return railcom_datachanged(data)
    elif header == 0x40:
        return lan_x_loco_info(data)

    return {
        "Type": "unknown",
        "Raw": data.hex(),
    }
