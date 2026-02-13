import socket
import time
import binascii

from gateway.core.config import *
from gateway.protocol.z21_protocol import lan_x_set_loco_drive


MODE = 128
LOCO_ADDRESS = 3


def main():
    print(f"Verbinde zu Z21 auf {Z21_IP}:{Z21_PORT}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        # 1. FAHREN (Vorwärts, Stufe 50)
        print("\nSende: Fahren Vorwärts (Stufe 50)")
        package = lan_x_set_loco_drive(LOCO_ADDRESS, 50, "forward", MODE)
        print(f"Packet: {package}")
        sock.sendto(package, (Z21_IP, Z21_PORT))

        print("...Fahre für 60 Sekunden...")
        time.sleep(60)


        # 2. FAHREN (Rückwärts, Stufe 70)
        print("\nSende: Fahren Rückwärts (Stufe 70)")
        package = lan_x_set_loco_drive(LOCO_ADDRESS, 70, "reverse", MODE)
        print(f"Packet: {package}")
        sock.sendto(package, (Z21_IP, Z21_PORT))

        print("...Fahre für 60 Sekunden...")
        time.sleep(60)

        # 3. ANHALTEN
        print("\nSende: ANHALTEN")
        package = lan_x_set_loco_drive(LOCO_ADDRESS, 0, "reverse", MODE)
        print(f"Packet: {package}")
        sock.sendto(package, (Z21_IP, Z21_PORT))

        print("\nTest abgeschlossen.")

    except Exception as e:
        print(f"\nFehler: {e}")
    finally:
        sock.close()


if __name__ == "__main__":
    main()