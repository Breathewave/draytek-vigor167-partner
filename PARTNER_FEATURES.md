# DrayTek Vigor 167 – Partner-Modus & Feature-Liste

> Firmware v5.4.0 (aus `v167_5.4.0.all` extrahiert, Rootfs unter `v540/rootfs/`).
> Alle Angaben stammen aus der statischen Analyse von `usr/etc/lib/libfeeds.so.1.0.0`
> und dem Kernel-Modul `lib/modules/iobank.ko` (Disassemblies in `analysis/`).
>
> **Gerätetyp:** Der Vigor 167 ist ein **VDSL2-Modem** – er kann über
> `exec operation_mode` als Bridge (empfohlen) oder mit integrierter
> Routing-Funktion betrieben werden. Die Bezeichnung „Router“ in der
> Firmware (z. B. `router_mode_show`) bezieht sich auf diesen Modus.

---

## 1. Was ist der Partner-Modus?

Der Vigor 167 enthält einen versteckten **Partner-Modus** (intern `partner mode`,
neben `normal` und `test mode`). Er ist die offizielle DrayTek-Schnittstelle für
Support- und Feldtechniker. Sobald er aktiv ist:

1. **Alle erweiterbaren CLI-Befehle** (`exec …` – siehe Kapitel 3) werden
   freigeschaltet; ohne Partner-Modus verweigern sie die Ausführung.
2. **`dray_authenticate()` liefert 1** – die Web-UI/CLI-Session wird nicht mehr
   gegen das Admin-Passwort geprüft (Anmelde-Bypass auf Systemebene).
3. In `cm` (dem CLI-Manager) wird `dray_check_default_button()` umgangen.

Aktivierung: `exec partner <8-stelliges Passwort>` (Passwort ist geräteabhängig,
siehe Kapitel 2). Deaktivierung: `exec partner off`.
Statusanzeige: `exec mode` → `Current mode: Route is in partner mode`.
Zustandsdatei: `/tmp/dray_partner_mode` (verschwindet nach Neustart – der Modus
muss nach jedem Reboot neu eingegeben werden, es sei denn `exec bi_mode on` wurde
gesetzt, der den Modus persistiert).

---

## 2. Das Partner-Passwort (gerätespezifisch)

Das 8-stellige Passwort wird aus der **Werk-MAC-Adresse** berechnet, die im
NAND-Flash-Loader-Bereich gespeichert ist (`iobank.ko`, Puffer
`iobank_buf+0xfef8`). Das ist die MAC, die auf dem **Aufkleber** des Geräts
steht (DrayTek-Präfix `00:1D:AA:…`), im Web-UI sichtbar unter **Status → WAN**
("MAC Address"). *Nicht* die LAN-Brücken-MAC (`br0`). Falls die WAN-MAC nicht
funktioniert: mit der LAN-MAC erneut berechnen (das Tool macht beides).

### Rekonstruierter Algorithmus (`generate_partner_password` in `iobank.ko`)

```
Konstanten (.rodata):
  S0 = "Vigor167"
  S1 = "delta"
  KEY = 5c 21 a7 3e 91 4b d2 68 0f bc 33 7a e5 14 89 c1
        52 af 26 70 d9 4e 1b f3 64 08 b7 95 2d ca 43
        ee 19 76 a8 57 c4 30 9b 6d               (40 Bytes)

1) 64-Byte-Block: [0:9]=S0, [9:14]=S1, [14:54]=KEY, Rest=0
2) XOR-Mischung:  off = 17 + (mac[3]+mac[4]+mac[5]) mod 23
                  block[off+i] ^= mac[i]  (i=0..5)
3) Digest = SHA-1(block)          (20 Bytes)
4) Passwort = für i=0..7:  ALPHABET[ digest[i] mod 62 ]
   ALPHABET = zyxwvutsrqponmlkjihgfedcba
              ZYXWVUTSRQPONMLKJIHGFEDCBA
              9876543210
```

### Berechnungs-Tool

```
python3 draytek_partner_password.py <MAC>
#   MAC als 00:1D:AA:93:7F:90 oder 001DAA937F90
# Beispiel-Ausgabe:
#   MAC-Adresse : 00:1D:AA:93:7F:90
#   Partner-PW  : jqZi0bzX
#   Befehl auf dem Gerät:  exec partner jqZi0bzX
```

Datei: [`draytek_partner_password.py`](draytek_partner_password.py)

---

## 3. Vollständige Befehls-Liste (`exec …`-CLI)

Alle CLI-Befehle, die in `libfeeds.so` als `dray_*`-Handler exportiert und über
die CLI-Tabelle von `draybox` registriert sind. „Partnersperre“ = Befehl prüft
`dray_authenticate()`/`is_partner_mode()` bzw. wird erst dann ausgeführt.

### 3.1 Zugang & Modus

| Befehl | Beschreibung |
|---|---|
| `exec partner <pw>` / `exec partner off` | Partner-Modus an/aus (siehe Kap. 2) |
| `exec mode` | Zeigt aktuellen Modus: `normal` / `partner` / `testing` |
| `exec bi_mode on\|off\|show` | **BI-Modus** (Boot-Interface / persistenter Partner-Zugriff) setzen – überlebt Neustarts |
| `exec bi_test start\|stop` | BI-Testmodus starten/stoppen (`/tmp/bi_test_enable`) |
| `exec telnet enable\|disable` | Telnet-Zugang zum Gerät an/abschalten |
| `exec Reboot_system <0\|…>` | Neustart anstoßen (auch ohne Reboot: `exec noreboot`) |
| `exec reboot` / mit `default` | Neustart mit bzw. auf Werks-Einstellungen (bestätigt) |
| `exec reboot_c` | Neustart mit aktueller Konfiguration (ohne Frage) |
| `exec reboot_d` | Neustart auf Werkseinstellungen (ohne Frage) |
| `exec services` | Status/Dienste anzeigen |
| `exec param set -h\|-c\|-m\|-p\|-o\|-i\|-f\|-t` | Factory-Parameter: Country Code, **MAC**, PNUM, ONUM, ICID, Feature-Bits, **Force-Telnet** – „The MAC setting takes effect after reboot router!“ |
| `exec model PNUM/ONUM/ICID <v>` / `exec model [cmd\|?]` / `CLEAR_ALL` | Modellanpassungswerte (PNUM/ONUM/ICID, Annex-Bits) setzen; `CLEAR_ALL` leert alle Settings |

### 3.2 WAN / DSL (die „Vigor-165-Stärken“)

| Befehl | Beschreibung |
|---|---|
| `exec dsl_mode <mode>` | DSL-Modus erzwingen (z. B. VDSL2 / VDSL2-BIS / ADSL2+) – im Web-UI nur eingeschränkt wählbar |
| `exec dsl_annex <annex>` | Annex A/B/C setzen |
| `exec dsl_35b_target <2048\|show\|…>` | **G.992.3/5 „35b“ Target-Rate/Overhead** setzen – wichtige Leistungs-Kontrolle gegen ISP-QoS |
| `exec dsl_35b_enhance <1\|status\|…>` | **35b-Enhancement** an/aus – zentraler Hebel für die hohen Upload-Raten, die den Vigor 165/167 auszeichnen |
| `exec dsl_dbg <action> <cmd>` | DSL-Debug: `enable 11` / `enable 20`, `diag`, `diag show\|clear\|download <ip>`, `vector <on/off/vd/fd/ff>` (Vektorsperrung bei FDX) |
| `exec dsl_st` | DSL-Status (kurz) |
| `exec dslinfo` | Ausgeführter DSL-Report (Modus, Raten, SNR, Dämpfung, Fehlerzähler) |
| `exec wan_tag_off <option>` | **Kundenvlan/Service-VLAN-Tags** (ADSL- bzw. VDSL2-VLAN) an/abschalten |
| `exec wan_mtu <size>` | WAN-MTU setzen |
| `exec setldip <IP>` | Local-Interface-IP/DSL-Parameter setzen (≠ 0.0.0.0) |
| `exec setmac <12 hex>` | WAN-MAC überschreiben (nach Reboot wirksam) |
| `exec setsno <12 hex>` | SNO (seriennummerartiger DSL-Wert) setzen |
| `exec setcc <2 hex>` | Country Code (0x12=DE u. a.) setzen |

### 3.3 LAN & Switch

| Befehl | Beschreibung |
|---|---|
| `exec lan_speed <speed>` | **LAN-Portgeschwindigkeit erzwingen** (10/100/1000, Auto) – z. B. gegen instabile 1G-Links |
| `exec lan_mtu <size>` | LAN-MTU setzen |
| `exec port_st` | Status aller Giga-Switch-Ports (Link/Negoziation) |
| `exec led on` / `exec led off` | Alle Port-LEDs zwingend an / wiederherstellen (`/usr/bin/sys led …`) |
| `exec button_def` / `button_def_check` | Default-Taster-Verhalten testen/definieren (`/proc/tc3162/default_button`) |
| `exec dot3ah_oam <if> <type> <action>` | 802.3ah OAM (WAN1): `passive_mode`, `remote_loopback_control`, `log show` |
| `exec y1731 <if> <action>` | ITU-T Y.1731 ETH OAM: `enable`, `ping <MAC> <level>`, `log show` |

### 3.4 Diagnose & Support

| Befehl | Beschreibung |
|---|---|
| `exec ping <ip>` | Ping (5 Packete) |
| `exec tracert <ip>` / `tracertICMP <ip>` | Traceroute (UDP/ICMP) |
| `exec date` | Zeit anzeigen |
| `exec sysinfo` | System-Infos: FW-Version, RC-Version, Build-Zeit, git-Branch/Rev |
| `exec fw_trxinfo` | Firmware-Upgrade-Status/Info |
| `exec coredump <log\|file> <show\|download>` | Coredump-Logs anzeigen / Coredump-Datei herunterladen |
| `exec dbg_shell <action>` | Debug-Shell an/abschalten (`enable`) |
| `exec process_dbg [<level>]` | Prozess-/CPU-Debug-Level setzen |
| `exec nat_prio show` / `nat_prio set <1234>` | NAT-Dienst-Priorität sortieren: [1] Port-Forwarding [2] DMZ [3] Port-Triggering [4] Local Host |

### 3.5 Fernwartung & Management

| Befehl | Beschreibung |
|---|---|
| `exec tr069 <soapenv> <soapenc> <acs_auth> <cpe_auth>` | TR-069 (CWMP) Remote-Management-Konfiguration (z. B. `soapenv soapenc 1 1`) |
| `exec tr069 log show` | TR-069-Log anzeigen |
| `exec myvigor_key show\|exchange\|generate <64 hex>\|write <64 hex>` | **MyVigor** Remote-Zugangs-Schlüssel anzeigen/aus tauschen/generieren |
| `exec myvigor_server <host\|0>` | MyVigor-Server setzen/entfernen |
| `exec operation_mode <0\|1>` | **Gerätemodus wechseln: 0 = Modem (Bridge), 1 = Router** – Neustart danach nötig („CPE is rebooting!“); `operation_mode router_mode_show <0\|1>` zeigt/aktiviert die Router-Funktionsanzeige (nur im Modem-Modus setzbar) |

### 3.6 Konfigurations-System (intern, ohne Partnersperre nutzbar)

| Befehl | Beschreibung |
|---|---|
| `exec cfg` | Konfiguration direkt aus CLI schreiben (PID-Adressraum) |
| `exec cfg_list_form` / `cfg_list_view` | Konfig-Formulare/Ansichten auflisten |
| `exec sys` | Systembefehle im PID-Adressraum |
| `exec test` | Interne Test-CLI |

---

## 4. Zugang (Shell & CLI)

- **Web-UI**: `http://192.168.1.1` – mit Partner-Modus ist die
  Authentifizierung für neue Sessions umgangen (Anmerkung: der Modus hält nur
  bis zum Neustart, außer `exec bi_mode on`).
- **Telnet**: `exec telnet enable` (im Partner-Modus) → `telnet <geräte-ip>` mit
  `root`/leer bzw. `admin` – danach `draybox` (die CLI-Shell mit allen
  `exec …`-Befehlen). Alternativ `exec param set -t 1` erzwingt Telnet
  persistent.
- **MyVigor-Remote**: nach `exec myvigor_key exchange` über die DrayTek-Cloud
  erreichbar.

## 5. Was der Vigor 167 damit (wie der 165) kann

Die für den 165 typischen „hervorragenden Stärken“, die hier ebenfalls
freigeschaltet bzw. gesteuert werden:

1. **VDSL2-Optimierung**: `dsl_35b_enhance` + `dsl_35b_target` → volle
   Down/Upstream-Raten trotz ISP-Spitzen-QoS.
2. **DSL-Modus-/Annex-Override** (`dsl_mode`, `dsl_annex`) → z. B.
   VDSL2-only, Annex-B/loopt-hru-Fallback.
3. **VLAN-Handling** (`wan_tag_off`) → korrekte/entfernte ISP-VLans.
4. **LAN-Port-Pinning** (`lan_speed`) → saubere 1G-Binds.
5. **OAM** (`dot3ah_oam`, `y1731`) → ISP-Diagnose vom Gerät aus.
6. **Remote-Fernwartung** (MyVigor + TR-069) + **Telnet**.
7. **MAC/SNO/CC-Override** (`setmac`, `setsno`, `setcc`, `param`) →
   Betriebsnummern-/Länderspezifika korrigieren.
8. **DSL-Debug-Logs** (`dsl_dbg diag download`) → Messequipment für
   Leitungsanalyse.
9. **Coredumps & Process-Debug** für Support-Deep-Dive.
10. **Permanenter Partner-Zugriff** über `exec bi_mode on` (überlebt Reboots).

## 6. Hinweise & Grenzen

- Der Partner-Modus ist ein Hersteller-Support-Feature. Alle Änderungen
  (MAC, VLAN, 35b) sind **persistent** im Flash (`/etc/seeds/config_data.json`)
  und sollten dokumentiert/gesichert werden (Web-UI → Backup) bevor sie
  gesetzt werden.
- `exec param set -m …` und `setmac` wirken erst **nach Neustart**.
- `exec partner off` + Neustart stellt den Normalbetrieb wieder her
  (außer persistierte Parameter).
- Analyse-Artefakte (Disassemblies, Symbole) liegen in `analysis/`.

## 7. Projektstruktur

```
draytek-vigor167/
├── draytek_partner_password.py    # Passwort-Generator (Kap. 2)
├── PARTNER_FEATURES.md            # dieses Dokument
├── analysis/                      # Disassemblies & Symbol-Listen
│   ├── libfeeds540_full.dis       # komplette libfeeds.so (MIPS)
│   ├── iobank_full.txt            # iobank.ko mit Relocations
│   ├── libfeeds540.sym.txt        # Symboltabelle
│   └── …
├── v540/                          # v5.4.0 Rootfs (kernel, squash, …)
└── v501/                          # v5.0.1 Rootfs (Vergleich)
```
