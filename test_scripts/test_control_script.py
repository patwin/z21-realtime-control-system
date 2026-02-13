import socket
import time
import binascii

from gateway.core.config import *
from gateway.protocol.z21_protocol import lan_x_set_loco_drive, lan_x_set_loco_function


MODE = 128
LOCO_ADDRESS = 3


def main():
    print(f"Verbinde zu Z21 auf {Z21_IP}:{Z21_PORT}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        # 1. SOUND AN
        print("\nSende: Sound AN")
        packet = lan_x_set_loco_function(LOCO_ADDRESS, 1, "on")
        print(f"Bytes: {packet}")
        sock.sendto(packet, (Z21_IP, Z21_PORT))

        print(f"Starte Lokomotive...")
        time.sleep(20)


        # 2. LICHT AN
        print("\nSende: Licht AN")
        packet = lan_x_set_loco_function(LOCO_ADDRESS, 0, "on")
        print(f"Bytes: {packet}")
        sock.sendto(packet, (Z21_IP, Z21_PORT))

        print(f"Schalte Licht an...")
        time.sleep(5)


        # 3. FAHREN (Vorwärts, Stufe 50)
        print("\nSende: Fahren Vorwärts (Stufe 50)")
        package = lan_x_set_loco_drive(LOCO_ADDRESS, 50, "forward", MODE)
        print(f"Packet: {package}")
        sock.sendto(package, (Z21_IP, Z21_PORT))

        print("...Fahre für 60 Sekunden...")
        time.sleep(60)


        # 4. FAHREN (Rückwärts, Stufe 70)
        print("\nSende: Fahren Rückwärts (Stufe 70)")
        package = lan_x_set_loco_drive(LOCO_ADDRESS, 70, "reverse", MODE)
        print(f"Packet: {package}")
        sock.sendto(package, (Z21_IP, Z21_PORT))

        print("...Fahre für 60 Sekunden...")
        time.sleep(60)

        # 5. ANHALTEN
        print("\nSende: ANHALTEN")
        package = lan_x_set_loco_drive(LOCO_ADDRESS, 0, "reverse", MODE)
        print(f"Packet: {package}")
        sock.sendto(package, (Z21_IP, Z21_PORT))

        print("...Halte an...")
        time.sleep(30)

        # 6. LICHT AUS
        print("\nSende: Licht AUS")
        packet = lan_x_set_loco_function(LOCO_ADDRESS, 0, "off")
        print(f"Bytes: {packet}")
        sock.sendto(packet, (Z21_IP, Z21_PORT))

        print(f"Schalte Licht an...")
        time.sleep(5)


        # 7. SOUND AUS
        print("\nSende: Sound AUS")
        packet = lan_x_set_loco_function(LOCO_ADDRESS, 1, "off")
        print(f"Bytes: {packet}")
        sock.sendto(packet, (Z21_IP, Z21_PORT))

        print(f"Schalte Lokomotive aus...")
        time.sleep(20)

        print("\nTest abgeschlossen.")

    except Exception as e:
        print(f"\nFehler: {e}")
    finally:
        sock.close()


if __name__ == "__main__":
    main()