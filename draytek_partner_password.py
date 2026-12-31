#!/usr/bin/env python3
"""
DrayTek Vigor 167 v5.4.0 - Partner Mode Password Generator
===========================================================

Der Partner-Modus (erweiterte Konfigurationsoptionen) wird im CLI-Befehl
    exec partner <password>
gesperrt. Das 8-stellige Passwort wird in der Firmware aus der MAC-Adresse
des Geräts berechnet (Kern-Modul iobank.ko, Funktion generate_partner_password).

Rekonstruierter Algorithmus
---------------------------
Konstanten (iobank.ko .rodata):
  S0 = b"Vigor167"
  S1 = b"delta"
  S2 = 40 Bytes (s. KEY_40_BYTES unten)

Schritte:
  1) 64-Byte-Block A (initiales Padding) wird mit 0x80 + Länge (54) gefüllt.
  2) Die 6 MAC-Byte werden per XOR in Block A gemischt:
       Index   = 17 + ((mac[3]+mac[4]+mac[5]) % 23)
       A[Index + i] ^= mac[i]   für i = 0..5
  3) SHA-1 über die 64 Bytes -> 20-Byte-Digest.
  4) Die ersten 8 Digest-Bytes werden in 8 Zeichen umgewandelt:
       ch = (digest_byte % 62)
       ch  ist in einer 62-zeichen-Tabell
         "zyxwvutsrqponmlkjihgfedcba"  +  "ZYXWVUTSRQPONMLKJIHGFEDCBA"  +  "9876543210"
       (d.h. index 0 -> 'z', 25 -> 'a', 26 -> 'Z', 51 -> 'A', 52 -> '9', 61 -> '0').

Ergebnis: 8-stelliges Passwort für `exec partner`.

Verwendung:
  python3 draytek_partner_password.py <MAC-Adresse>
  z.B.  python3 draytek_partner_password.py 00:1D:AA:93:7F:90
        python3 draytek_partner_password.py 001DAA937F90
"""
import sys
import hashlib

# ---------------------------------------------------------------
# Konstanten
# ---------------------------------------------------------------
S0 = b"Vigor167"
S1 = b"delta"
KEY_40_BYTES = bytes.fromhex(
    "5c21a73e914bd2680fbc337ae51489c152af2670d94e1bf36408b7952dca43ee1976a857c4309b6d"
)

# 62-Zeichen-Alphabet (rekonstruiert aus generate_password)
ALPHABET = "zyxwvutsrqponmlkjihgfedcbaZYXWVUTSRQPONMLKJIHGFEDCBA9876543210"


def parse_mac(s: str) -> bytes:
    """Akzeptiert 'AA:BB:CC:DD:EE:FF', 'AABBCCDDEEFF' oder '00:1D:AA:93:7F:90'."""
    h = s.upper().replace(":", "").replace("-", "")
    if len(h) != 12:
        raise ValueError("MAC-Adresse muss 6 Byte (12 Hex-Zeichen) sein, z.B. 00:1D:AA:93:7F:90")
    return bytes.fromhex(h)


def generate(mac_bytes: bytes) -> str:
    if len(mac_bytes) != 6:
        raise ValueError("MAC muss 6 Byte sein")

    # --- Block A aufbauen (64 Byte) ---
    A = bytearray(64)
    A[0:9] = S0                      # "Vigor167\0"
    A[9:14] = S1                     # "delta\0"
    A[14:54] = KEY_40_BYTES          # 40 Bytes
    # (Rest ist bereits 0; Padding-Info wird durch XOR-Schritt ergänzt)

    # --- MAC in den Block einmixen ---
    s = (mac_bytes[3] + mac_bytes[4] + mac_bytes[5]) % 23
    base = 17 + s
    for i in range(6):
        A[base + i] ^= mac_bytes[i]

    # --- SHA-1 Digest ---
    digest = hashlib.sha1(bytes(A)).digest()  # 20 Bytes

    # --- Erste 8 Bytes -> 8 Zeichen ---
    out = []
    for i in range(8):
        r = digest[i] % 62
        out.append(ALPHABET[r])
    return "".join(out)


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        print()
        print("Aufruf:  python3 draytek_partner_password.py <MAC>")
        sys.exit(1)

    mac = parse_mac(sys.argv[1])
    pw = generate(mac)

    print(f"MAC-Adresse : {mac.hex(':').upper()}")
    print(f"Partner-PW  : {pw}")
    print()
    print("Befehl auf dem Gerät:")
    print(f"  exec partner {pw}")


if __name__ == "__main__":
    main()
