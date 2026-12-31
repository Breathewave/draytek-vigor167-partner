# DrayTek Vigor 167 – Partner Mode Toolkit

> **Bilingual:** [Deutsch](#german) · [English](#english)

---

## German

### DrayTek Vigor 167 – Partner-Modus-Toolkit

Dieses Repo enthält ein Rekonstruktions-Tool und die vollständige Dokumentation
des versteckten **Partner-Modus** der DrayTek Vigor 167 Firmware (v5.4.0),
herausgearbeitet durch statische Analyse der Firmware-Binaries.

> **Hinweis:** Der Vigor 167 ist primär ein **VDSL2-Modem** (Bridge-Betrieb),
> das optional per `exec operation_mode 1` auch als Router laufen kann.

### Inhalt

| Datei | Beschreibung |
|---|---|
| `draytek_partner_password.py` | Passwort-Generator für den Partner-Modus |
| `PARTNER_FEATURES.md` | Komplette Befehls- und Feature-Liste (Doku) |
| `LICENSE` | MIT |

### Passwort berechnen

Das Partner-Passwort (8 Zeichen) wird geräteabhängig aus der **Werk-MAC-Adresse**
bereknet (die MAC vom Aufkleber, im Web-UI sichtbar unter *Status → WAN*).

```bash
python3 draytek_partner_password.py 00:1D:AA:93:7F:90
```

```
MAC-Adresse : 00:1D:AA:93:7F:90
Partner-PW  : jqZi0bzX

Befehl auf dem Gerät:
  exec partner jqZi0bzX
```

Format der MAC: `AA:BB:CC:DD:EE:FF` oder `AABBCCDDEEFF`.
Nur Python 3 (Standard-Bibliothek, keine Abhängigkeiten) erforderlich.

### Aktivierung am Gerät

```
exec partner <Passwort>     # Partner-Modus aktivieren
exec mode                   # Status prüfen ("partner mode")
exec partner off            # wieder abschalten
```

Der Modus hält bis zum Neustart. Für dauerhaften Zugriff:
`exec bi_mode on` (persistiert im Flash).

### Freigeschaltete Funktionen (Auszug)

- **VDSL2-Optimierung**: `exec dsl_35b_enhance`, `exec dsl_35b_target`
- **DSL-Modus/Annex**: `exec dsl_mode`, `exec dsl_annex`
- **VLAN-Tags**: `exec wan_tag_off`
- **LAN-Port-Pinning**: `exec lan_speed`
- **OAM-Diagnose**: `exec dot3ah_oam`, `exec y1731`
- **DSL-Debug**: `exec dsl_dbg` (inkl. `diag download`)
- **MAC/SNO/Country-Override**: `exec setmac`, `exec setsno`, `exec setcc`, `exec param set`
- **Fernwartung**: `exec tr069`, `exec myvigor_key`, `exec telnet`
- **Coredumps**: `exec coredump`

→ Details in [`PARTNER_FEATURES.md`](PARTNER_FEATURES.md).

### Analyse-Methode

Die Firmware (`v167_5.4.0.all`) wurde entschlüsselt, das Rootfs extrahiert und
die relevanten Binaries disassembliert (MIPS, `llvm-objdump`):

- `usr/etc/lib/libfeeds.so.1.0.0` – CLI-Handler, Auth-Logik, Partner-Modus
- `lib/modules/iobank.ko` – Kernel-Modul mit `generate_partner_password()`
- `usr/bin/cm`, `usr/bin/draybox` – CLI-Manager

Wichtige Symbole: `dray_cmd_partner`, `is_partner_mode`, `set_partner_mode`,
`dray_authenticate`, `generate_partner_password`.

### Hinweis

Der Partner-Modus ist ein Hersteller-Feature für Support-Techniker. Änderungen
an MAC, VLAN und DSL-Parametern sind persistent im Flash – vor Experimenten
ein Konfig-Backup im Web-UI erstellen.

---

## English

### DrayTek Vigor 167 – Partner Mode Toolkit

This repository contains a reconstructed tool and full documentation of the
hidden **partner mode** in the DrayTek Vigor 167 firmware (v5.4.0), derived
from static analysis of the firmware binaries.

> **Note:** The Vigor 167 is primarily a **VDSL2 modem** (bridge operation),
> optionally running as a router via `exec operation_mode 1`.

### Contents

| File | Description |
|---|---|
| `draytek_partner_password.py` | Password generator for partner mode |
| `PARTNER_FEATURES.md` | Complete command & feature reference |
| `LICENSE` | MIT |

### Computing the password

The 8-character partner password is derived per-device from the
**factory MAC address** (the MAC printed on the label, visible in the Web UI
under *Status → WAN*).

```bash
python3 draytek_partner_password.py 00:1D:AA:93:7F:90
```

```
MAC-Adresse : 00:1D:AA:93:7F:90
Partner-PW  : jqZi0bzX

Command on the device:
  exec partner jqZi0bzX
```

MAC format: `AA:BB:CC:DD:EE:FF` or `AABBCCDDEEFF`.
Requires only Python 3 (standard library, no dependencies).

### Enabling on the device

```
exec partner <password>      # enter partner mode
exec mode                    # check status ("partner mode")
exec partner off             # leave partner mode
```

The mode lasts until reboot. For persistent access:
`exec bi_mode on` (stored in flash).

### Unlocked capabilities (selection)

- **VDSL2 tuning**: `exec dsl_35b_enhance`, `exec dsl_35b_target`
- **DSL mode/annex**: `exec dsl_mode`, `exec dsl_annex`
- **VLAN tags**: `exec wan_tag_off`
- **LAN port pinning**: `exec lan_speed`
- **OAM diagnostics**: `exec dot3ah_oam`, `exec y1731`
- **DSL debug**: `exec dsl_dbg` (incl. `diag download`)
- **MAC/SNO/country override**: `exec setmac`, `exec setsno`, `exec setcc`, `exec param set`
- **Remote management**: `exec tr069`, `exec myvigor_key`, `exec telnet`
- **Coredumps**: `exec coredump`

→ Full details in [`PARTNER_FEATURES.md`](PARTNER_FEATURES.md).

### Analysis method

The firmware (`v167_5.4.0.all`) was decrypted, the rootfs extracted and the
relevant binaries disassembled (MIPS, `llvm-objdump`):

- `usr/etc/lib/libfeeds.so.1.0.0` – CLI handlers, auth logic, partner mode
- `lib/modules/iobank.ko` – kernel module containing `generate_partner_password()`
- `usr/bin/cm`, `usr/bin/draybox` – CLI manager

Key symbols: `dray_cmd_partner`, `is_partner_mode`, `set_partner_mode`,
`dray_authenticate`, `generate_partner_password`.

### Note

Partner mode is a vendor feature intended for support engineers. Changes to
MAC, VLAN and DSL parameters persist in flash – create a configuration backup
in the Web UI before experimenting.
