# AirPrint Linux (Armbian / Raspberry Pi / Debian / Ubuntu)

**Language:** **English** | [Tiếng Việt](README.vi.md)

Turn any **Armbian** board (Amlogic S905W/S905X TV Box, Orange Pi, NanoPi, Banana Pi, Rockchip RK3318/RK3566, Allwinner H3/H6), **Raspberry Pi**, or **Debian / Ubuntu** PC (`arm64`, `armhf`, `amd64`) into a complete **multi-printer AirPrint / IPP Wireless Print Server**.

Includes **CUPS + Avahi AirPrint/mDNS**, **USB Plug-and-Play auto-setup (`udev`)**, **SANE Document Scanner + Wireless AirScan (`eSCL`) + 1-Click Photocopy**, a curated stack of **open-source multi-vendor printer drivers** (Canon CAPT, HP `foo2zjs`/`hpijs`, Brother `brlaser`, Samsung/Xerox `SpliX`, Epson `ESC/P-R`, `Gutenprint`, Brother `P-Touch`/`QL`, `DYMO`, `IPP Everywhere`, `Raw Queue`), a lightweight **bilingual (EN/VI) Obsidian Cyber Glass Web UI** on port `:8088`, and an optional **Linux USB Printer Gadget (`g_printer`) bridge** so you can print via **Wi-Fi AirPrint and direct PC USB simultaneously**.

- **Author & Maintainer:** [Vũ Tuyển](https://www.facebook.com/TWFyaW9uMDAx)
- **Version:** `16/12/2026-2`
- **License:** GNU GPL-3.0-or-later ([LICENSE](LICENSE))
- **Ultra-compact ESP32-S3 microcontroller edition (no Linux required):** https://github.com/marion001/ESP32s3_N16R8-AirPrint

```text
  iOS / macOS / Windows / Android / Browser / POS    Direct PC USB Cable (Optional)
                 │  Wi-Fi / LAN (mDNS + IPP :631 + RAW :9100+ + Web :8088)   │
                 ▼                                                           ▼
      ┌───────────────────────────────────────────────────────────────────────────┐
      │                Armbian / Raspberry Pi / Linux SBC                         │
      │  • Obsidian Cyber Glass Web UI (:8088, pure Python 3, ~15 MB RAM)         │
      │  • CUPS 2.4+ Spooler (:631) + RAW TCP 9100+ Bridge + Avahi AirPrint       │
      │  • Open-Source Drivers: captdriver, foo2zjs, brlaser, splix, ...          │
      │  • Optional USB OTG Gadget (/dev/g_printer0 → CUPS lp bridge)             │
      └───────────────────────────────────────────────────────────────────────────┘
                 │  USB Host Ports (1–4+ printers via USB Hub)
                 ▼
      Canon LBP2900 / HP P1102 / Brother HL / Epson / Thermal Label Printers
```

---

## Key Features

- **Ultra-lightweight & Cross-Architecture (`Architecture: all`):** Pure **Python 3 standard library** backend (~15 MB RAM, zero Node.js / pip / external Python dependencies; fully compatible with Python 3.10–3.13 including Debian Trixie).
- **Multi-Printer Hub:** Attach multiple USB printers (directly or via a powered USB hub) to a single board and share all of them over AirPrint, IPP (`:631`), and **RAW TCP `9100+`** simultaneously.
- **Built-in Multi-Printer RAW TCP `9100+` (JetDirect / AppSocket) Bridge:** Automatically assigns and **permanently pins** port **`9100`, `9101`, `9102`, ...** per printer in `/var/lib/airprint-linux/raw9100_ports.json` (so Windows/POS port numbers never shift across reboots, renames, or default-printer changes), advertised via Avahi (`_pdl-datastream._tcp`) with one-click **`Copy 9100`** on every printer card. Incoming jobs spool cleanly through CUPS (`-o raw` for native Windows/POS/Thermal/PCL/PS streams, automatic filter rendering for raw `%PDF-`) so there is **zero USB lock conflict with AirPrint** and every RAW job appears live in the Web UI queue (toggleable via `AIRPRINT_RAW9100=1/0` or System tab).
- **USB Plug-and-Play Auto-Setup (`udev`):** Plug in any supported USB printer and `99-airprint-usb-autopnp.rules` + `auto-add-usb-printer.py` automatically detects the device, picks the highest-scoring open-source PPD (`captdriver`, `foo2zjs`, `brlaser`, `splix`, `gutenprint`, `ptouch`, `dymo`, `everywhere`, `raw`), creates a shared CUPS queue, and advertises it on AirPrint with zero clicks (toggleable via `AIRPRINT_AUTO_ADD=1/0`).
- **Wireless Document Scanner & 1-Click Photocopy (SANE + AirScan eSCL):**
  - Scan from any USB or network multifunction printer/scanner supported by **SANE** (`sane-utils` + `sane-airscan`) directly in the browser to **JPEG, PNG, or PDF** at `75 / 150 / 300 / 600 DPI` (Color / Grayscale / B&W, Flatbed or ADF).
  - **1-Click Photocopy:** Scan a page and automatically forward it straight to any configured printer.
  - **Built-in AirScan (eSCL) server** at `http://<SERVER-IP>:8088/eSCL` advertised via Avahi (`_uscan._tcp`) so **macOS Image Capture, Windows Scan, and Mopria/iOS** can scan wirelessly too.
- **Bilingual Obsidian Cyber Glass Web UI on Port `:8088`** *(English default + instant `EN | VI` switcher; real-time **SSE `/events`** hub with `<5 ms` cached state; never conflicts with existing `apache2:80`, `nginx:80`, or `:5000` services)*:
  - Drag-and-drop printing for **PDF, JPG, PNG, WebP, and TXT** files across **29 standard market paper sizes with exact `mm` dimensions** (`A4`, `A5`, `A6`, `A3`, `B5 JIS/ISO`, `B4`, `B6`, `US Letter`, `Legal`, `Folio/F4`, `Executive`, `Statement`, `4×6` / `5×7` Photo, `Postcard`, `DL/C5/C6/#10/Monarch` Envelopes, `100×150 / 100×100 / 75×100 / 50×30 mm` shipping labels, `K80 / K58` thermal receipts) — plus CUPS `ReadyPaperSizes` so iPhone/iPad/Android AirPrint displays all supported paper sizes cleanly.
  - Full print job control: target printer, copies, **auto or manual duplex (All / Odd / Even / Reverse order)**, **N-up (1 / 2 / 4 / 6 / 9 pages per sheet)**, orientation, and color/grayscale mode.
  - **Live Hardware Status & Fault Alerts:** Universal USB unplugged / powered-off detection via Linux `/sys/bus/usb/devices` for **every USB printer brand**, CUPS IPP `Alerts:` classification (Paper Jam, Out of Paper, Cover Open, No Cartridge, Low Toner, Offline), plus direct read-only `libusb` `GetExtendedStatus` probing for idle Canon CAPT printers (`LBP2900/3000/3010/6000`).
  - **Print Queue & History with Document Names:** Displays the exact printed filename (`PDF`, `JPEG`, `Test Page`…), human-readable file size, newest-first order, and real job status (`Processing`, `Completed`, `Canceled`, `Failed`).
  - **2-Sided ID Card Composer (ID-1 `85.6 × 54 mm`):** Upload front & back photos, arrange at true physical scale on A4 in the browser, and print with one click.
  - **Dedicated `Logs` Tab:** Inspect live CUPS `error_log`, `systemd` service journals, kernel `dmesg` USB events, toggle CUPS Debug mode, download `.txt` diagnostics, and **Reset USB Printers** in one click.
  - **Dedicated `Password` Tab & CLI Recovery (`airprint-passwd`):** Optional password-only Web UI login protection (with show/hide checkbox, `PBKDF2-HMAC-SHA256`, `HttpOnly` sessions, 12-character Recovery Code, and `sudo airprint-passwd show / set / disable` CLI tool) — AirPrint (`:631`) and AirScan (`/eSCL`) continue working seamlessly on LAN.
  - **Dedicated `Updates` Tab (`version.json`):** Checks `marion001/AirPrint-Linux-Server` every 12 hours (or on demand) to pull new printer auto-matching rules, scripts, and Web UI updates safely while preserving CUPS queues and auth config (`AIRPRINT_AUTO_UPDATE=1/0`).
- **Optional Simultaneous USB + Wi-Fi Printing (`g_printer`):** On boards with a Linux USB Device Controller (`/sys/class/udc/*` such as Amlogic S905W, Orange Pi Zero 2W/3/PC, Raspberry Pi Zero/4), enabling `airprint-usb-gadget` exposes the board's OTG port as a virtual USB printer for your PC while merging USB and Wi-Fi print jobs safely through the CUPS queue.

---

## Supported Hardware & OS Platforms

| Category | Supported Systems & Architectures |
|---|---|
| **CPU Architectures** | `arm64` (aarch64), `armhf` (armv7l), `amd64` (x86_64) |
| **Single-Board Computers** | Armbian TV Boxes (Amlogic S905W/S905X/S905X3, Rockchip RK3318/RK3328/RK3566, Allwinner H3/H6/H616), Orange Pi, NanoPi, Banana Pi, Raspberry Pi (Zero 2W / 3 / 4 / 5) |
| **Linux Distributions** | Armbian (Bookworm / Trixie / Noble), Raspberry Pi OS, Debian 11/12/13, Ubuntu 20.04/22.04/24.04+ |
| **Containers** | Docker & Docker Compose (CasaOS, Portainer, Proxmox LXC/VM, OpenMediaVault, Unraid) |

---

## Complete List of Supported Printers

Because AirPrint Linux runs the full native CUPS filter pipeline on Linux, a standard installation registers **5,413+ CUPS PPD printer profiles** (`lpinfo -m | wc -l`) out of the box (3,590 Gutenprint, 1,049 HPIJS/brlaser/SpliX/c2esp, 586 Epson ESC/P-R, 98 foo2zjs, 36 Brother P-Touch/QL, 25 DYMO, 14 Canon CARPS, 2 Canon CAPT + IPP Everywhere + Raw Queue + Canon UFR II helper):

| Driver Stack | Package / Source | Protocol | Supported Brands & Representative Models |
|---|---|---|---|
| **Canon CAPT (`captdriver`)** | Built natively from `ValdikSS/captdriver` (`val` branch — large-page streaming + hardware fault alerts) + automatic CUPS USB anti-race patch (`cups#1461` on CUPS < 2.4.17) | CAPT / Hi-SCoA | **Canon Laser Shot / i-SENSYS:** `LBP2900`, `LBP2900B`, `LBP3000`, `LBP3010`, `LBP3018`, `LBP3050`, `LBP6000` |
| **Canon CARPS (`carps-cups`)** | Built natively from `ondrej-zary/carps-cups` (`rastertocarps` + PPDs) | CARPS v1 (GPL-2.0) | **Canon imageCLASS / LaserBase:** `MF3110`, `MF3220`, `MF3240`, `MF5630`, `MF5650`, `MF5730`, `MF5750`, `MF5770`, `D320`, `D340`, `D383`, `PC-D320/D340`, `LBP-1120` (CARPS) |
| **Canon UFR II / UFRII LT (`cnrdrvcups-ufr2`)** | Official Canon Linux `.deb` (`arm64` / `amd64`) via [`install-canon-ufrii.sh`](scripts/install-canon-ufrii.sh) + SANE `sane-pixma` | UFR II / UFRII LT / CARPS2 | **Canon imageCLASS / i-SENSYS:** **`MF4122` (`04a9:26a3`, scan works out-of-the-box via SANE `pixma`)**, `MF4120/4140/4150`, `MF3010`, `MF4410/4450`, `MF4720`, `MF244dw`, `LBP6030`, `LBP6230dn`, `LBP151dw` |
| **HP ZjStream / XQX / QPDL / LAVA / HiPERC (`foo2zjs`)** | `printer-driver-foo2zjs` | ZjStream, XQX, QPDL, LAVA, HBPL, HiPERC | **HP LaserJet:** `1000`, `1005`, `1018`, `1020`, `P1005`, `P1006`, `P1007`, `P1008`, `P1505`, `M1005`, `M1120`, **`P1102`**, **`P1102w`**, `P1566`, `P1606dn`, `M1132`, `M1212nf`, `CP1025`, `CP1025nw`, `M12a` · **Konica Minolta** `magicolor 2300/2430/2530` · **Oki** `C301/C310/C510` · **Ricoh** `SP 100/112/200` · **Lexmark** `C500` · **Xerox** `Phaser 6110/6115` |
| **Brother Laser GDI (`brlaser`)** | `printer-driver-brlaser` | Brother PJL / RLE | **Brother Mono Laser:** `HL-1110/1111/1112`, `HL-1200/1201/1210W`, `HL-2030/2140/2240D/2270DW`, `HL-L2300D/L2320D/L2321D/L2340DW/L2360D`, `DCP-1510/1600/1601/1610W/7030/7055/7065DN/L2500D/L2520D/L2540DW`, `MFC-7360N/7860DW/L2700DW` |
| **Samsung / Xerox / Dell / Toshiba (`SpliX`)** | `printer-driver-splix` | SPL2 / SPLc / QPDL | **Samsung:** `ML-1510/1520/1610/1630/1640/1660/1665/1670/1710/1740/1860/1865/2010/2150/2160/2165/2250/2510/2525/2580/2850/3050`, `SL-M2020/M2070`, `SCX-3200/3400/4200/4300/4500/4600`, `CLP-300/310/315/320/325/360/600` · **Xerox Phaser:** `3117/3122/3124/3140/3150/3160/6110` · **Dell** `1100/1110` · **Toshiba** `e-STUDIO 180S` |
| **HP Inkjet & Office (`HPIJS` / HPLIP)** | `printer-driver-hpijs` | PCL 3 GUI / PCL 5 / Lidil | **HP** `DeskJet`, `OfficeJet`, `Photosmart`, `ENVY`, `Ink Tank`, `Smart Tank`, `LaserJet` (hundreds of legacy & office models) |
| **Gutenprint (`gutenprint`)** | `printer-driver-gutenprint` | BJL/BJRaster, ESC/P, PCL, Dye-Sub | **Canon PIXMA** (`MG/MP/MX/iP/E/TS/G` series), **Epson** Stylus / WorkForce / **LQ 24-pin dot-matrix**, **HP** PCL, **Lexmark**, **Olympus**, **Sony**, **DNP**, **Shinko** photo printers |
| **Epson Inkjet (`ESC/P-R`)** | `printer-driver-escpr` | ESC/P-R | **Epson** `EcoTank L110/L120/L130/L210/L220/L310/L360/L380/L805/L1300/L1800/L3110/L3150/L3210/L3250`, `Expression`, `WorkForce` |
| **Brother Label (`P-Touch` / `QL`)** | `printer-driver-ptouch` | Brother PTCBP / Raster | **Brother** `QL-500/550/570/580N/600/700/710W/720NW/800/810W/820NWB`, `PT-P700/P750W/2430PC/1230PC` |
| **DYMO Label (`dymo`)** | `printer-driver-dymo` | DYMO Raster | **DYMO** `LabelWriter 300/310/320/330/400/450/4XL`, `LabelManager` |
| **Kodak Inkjet (`c2esp`)** | `printer-driver-c2esp` | ESP / Kodak | **Kodak** `ESP`, `Hero`, `Office` AIO series |
| **Standard Office & Driverless** | `cups-filters` (`everywhere` / `generic`) | IPP Everywhere, PCL 5/5e/6, PostScript, PDF | Any modern USB/LAN printer supporting **IPP Everywhere / AirPrint / PCL5 / PostScript / BR-Script / KPDL** (HP, Brother, Kyocera, Ricoh, Xerox, Canon, Pantum, Lexmark) |
| **Thermal Receipt & Shipping Labels** | CUPS `Raw Queue` or Vendor PPD | TSPL, ZPL, EPL2, CPCL, EZPL, ESC/POS | **Xprinter** (`XP-420B/470B/350B/80C/58IIH`), **Zebra** (`ZD220/GK420/LP2844`), **TSC**, **HPRT**, **Rongta**, **Gprinter**, **Godex**, **Epson TM-T82/T88** |

> **Note for Canon imageCLASS MF4122 (`04a9:26a3`) & UFR II / UFRII LT printers:**
> - **Scanning** works **out of the box** via SANE (`sane-pixma`) — plug in USB and scan/AirScan immediately.
> - **Printing** requires Canon's official Linux UFR II `.tar.gz` driver (has native `arm64` & `amd64` `.deb` packages). Download it from Canon Support and run:
>   `sudo bash /opt/airprint-linux/scripts/install-canon-ufrii.sh /path/to/linux-UFRII-drv-*.tar.gz`
>
> **Note for HP LaserJet Pro P1102 / P1102w / P1566 / M1132:** If your printer still exposes the virtual *HP Smart Install* CD-ROM drive instead of a USB printer interface, plug it into a Windows PC **once** and disable Smart Install using HP's official `SIUtility.exe`.
>
> **Note for HP XQX models requiring `.dl` firmware (`1018`, `1020`, `P1005`, `P1006`, `P1007`, `P1008`, `P1505`):** Download the printer's firmware once via `sudo getweb p1006` (replace `p1006` with your model) so `foo2zjs` udev rules auto-load it on USB plug-in.

---

## Installation (3 Portable Methods)

Choose the method that best fits your system.

### Method 1 — One-Command Universal Installer (`install.sh`) *(Recommended)*

Works on **Armbian, Raspberry Pi OS, Debian, and Ubuntu** (`arm64` / `armhf` / `amd64`). Installs CUPS, Avahi AirPrint, all open-source drivers in a single fast APT batch, compiles **`captdriver`** natively for your CPU, and enables the systemd services:

```bash
git clone https://github.com/marion001/AirPrint-Linux-Server.git
cd AirPrint-Linux-Server
sudo bash install.sh
```

**Optional environment variables:**
```bash
# Change Web UI port (default: 8088)
sudo AIRPRINT_PORT=8090 bash install.sh

# Skip building Canon captdriver (faster if you don't own a Canon LBP CAPT printer)
sudo SKIP_CAPT=1 bash install.sh
```

### Method 2 — Portable `.deb` Package (`Architecture: all`)

One single `.deb` package installs cleanly across `arm64`, `armhf`, and `amd64` Debian-family systems:

```bash
# 1. Install the prebuilt package from dist/
sudo apt update
sudo apt install -y ./dist/airprint-linux_2026.12.13-2_all.deb

# 2. (Optional) If using Canon LBP2900/3000/3010, build & install captdriver:
sudo bash /opt/airprint-linux/scripts/install-captdriver.sh
```

To rebuild the `.deb` package yourself after modifying code or UI:
```bash
bash scripts/build-deb.sh
# Output: dist/airprint-linux_<version>_all.deb
```

### Method 3 — Docker / Docker Compose *(CasaOS / Portainer / Proxmox / NAS)*

Uses `network_mode: host` (required for Avahi mDNS AirPrint discovery) and passes `/dev/bus/usb` directly into the container:

```bash
cd docker
docker compose up -d --build
```

Stop or inspect logs:
```bash
docker compose logs -f
docker compose down
```

---

## Running, Managing & Daily Usage

### 1. Access the Interfaces

| Service | URL | Purpose |
|---|---|---|
| **Obsidian Web UI (`EN \| VI`)** | `http://<SERVER-IP>:8088` | Manage printers, USB Auto-PnP, quick print, **Scan & 1-Click Photocopy**, ID card composer, telemetry & logs |
| **AirScan (eSCL) Endpoint** | `http://<SERVER-IP>:8088/eSCL` | Wireless scanner discovery via Avahi `_uscan._tcp` for macOS Image Capture, Windows Scan & Mopria |
| **CUPS Web Admin** | `http://<SERVER-IP>:631` | Advanced CUPS configuration, PPD defaults, raw printer administration |

#### Web UI Navigation Tabs (`:8088`)

| Tab | Purpose |
|---|---|
| **Printers** | Live printer cards (SSE `/events`), hardware/USB fault alerts, 1-click Test Page, Rename, Copy IPP, Quick Print (29 paper sizes with `mm`), newest-first Job History with document names |
| **Diagnostics** | USB and queue changes since Web UI startup, recent CUPS results, CAPT details, and test-page tracking |
| **Scan & Copy** | SANE document scanner (JPEG/PNG/PDF, 75–600 DPI), saved scan gallery, 1-Click Photocopy, AirScan `/eSCL` endpoint |
| **Add Printer** | Manual USB/network printer discovery (`lpinfo`), smart PPD driver search across 5,413+ profiles |
| **ID Card** | 2-sided ID-1 (`85.6 × 54 mm`) card composer on A4 with live browser preview & 1-click print |
| **System & OTG** | CPU/RAM/disk telemetry, `systemd` service status, USB Auto-PnP toggle, Linux USB Gadget (`g_printer`) bridge + `lsusb` |
| **Logs** | Live `CUPS error_log`, `systemd` journal, kernel `dmesg`, CUPS Debug toggle, `.txt` report download, 1-click **Reset USB Printers** |
| **Password** | Enable/change/disable password-only Web UI lock (with show/hide checkbox & red topbar **Sign Out** button), 12-char Recovery Code & `airprint-passwd` CLI guide |
| **Updates** | Check `version.json` on GitHub, view release notes, toggle 12h Auto-Update, and apply 1-click online updates |

### 2. Plug-and-Play USB Printers & Manual Setup

- **Automatic (Plug & Play — default):** Simply plug your USB printer into the Armbian / Linux board and power it on. Within ~3 seconds, `udev` runs `auto-add-usb-printer.py`, selects the best open-source PPD (`CanonLBP-2900-3000.ppd`, `HP-LaserJet_Pro_P1102.ppd`, `brlaser`, `splix`, etc.), and shares it via **AirPrint** and **IPP** automatically.
- **Manual / Network Printers:** Open `http://<SERVER-IP>:8088` → click **Add Printer** → **Scan Devices** → choose a device, search/pick a custom PPD, set a queue name, and click **Add Printer & Share via AirPrint**.

### 3. Print & Scan from Client Devices

- **iPhone / iPad / macOS (AirPrint & AirScan):** Open any document/photo → **Share → Print** for printing, or open **Image Capture / Printers & Scanners** on macOS to scan wirelessly via AirScan (`_uscan._tcp`).
- **Android (Mopria / Default Print Service):** Settings → Connected devices → Printing → Default Print Service detects shared printers on the same Wi-Fi LAN.
- **Windows 10 / 11:** Click **Copy IPP** on the Web UI to copy `http://<SERVER-IP>:631/printers/<QueueName>` → **Settings → Bluetooth & devices → Printers & scanners → Add manually → Select a shared printer by name** → paste the IPP URL (uses built-in *Microsoft IPP Class Driver*).
- **Any Browser (`EN | VI` toggle in top bar):** Drag & drop PDF/images onto `http://<SERVER-IP>:8088` to print, or open the **Scan & Copy** tab to scan to JPEG/PNG/PDF and run **1-Click Photocopy**.

### 4. Simultaneous USB + Wi-Fi Printing (Linux USB Printer Gadget `g_printer`)

Turn your Armbian TV Box or SBC into a **virtual USB printer plugged directly into your PC** while continuing to serve **AirPrint / Wi-Fi** on the same physical printer — all jobs merge safely through CUPS with zero USB cable swapping or hardware USB switches.

#### Hardware Prerequisite & +5V VBUS Safety Warning

> **CRITICAL SAFETY WARNING (USB-A to USB-A Male Cable):**
> Many Android TV Boxes (Amlogic S905W/S905X, Rockchip, Allwinner) supply `+5V` directly on their USB OTG port even when powered by their own 5V DC adapter. **Never connect an unmodified 4-wire USB-A-to-USB-A cable directly between an active TV Box and a PC** — shorting two live 5V power rails together can cause reboots or burn USB power ICs!
>
> **Safe cable setup:** Use a **3-wire data-only USB-A cable** (cut the red `+5V` wire, or place a tiny strip of Kapton/electrical tape over the outer `+5V` pin on one USB-A plug — leaving only **GND, D+, and D-** connected). Keep the TV Box powered by its own 5V power adapter.

#### Step-by-Step Setup

1. **Check OTG UDC hardware support:**
   ```bash
   ls /sys/class/udc
   # Example output on Amlogic S905W: c9100000.usb
   ```
   *(If empty, your board has no Linux USB Device Controller or its Device Tree locks the port to `host` mode.)*
2. **Wire the two ports properly:**
   - **USB Host port** (normal USB port) → connect to the **physical printer** (Canon LBP2900, HP P1102, etc.).
   - **USB OTG port** *(usually the ROM-flashing port used for USB Burning Tool)* → connect the **+5V-isolated USB-A-to-A cable** to your **Windows / Linux PC**.
3. **Enable the USB Gadget bridge** via the Web UI (**System & OTG → Start USB Gadget**) or via CLI:
   ```bash
   sudo systemctl enable --now airprint-usb-gadget
   ls -l /dev/g_printer0
   ```
4. **Install the virtual USB printer driver on Windows:**
   - **Mode A — `AIRPRINT_GADGET_RAW=0` *(Default & Recommended for Canon LBP2900 and all CUPS printers)*:**
     - Windows detects a new USB printer (`AirPrint Linux USB Bridge` on port `USB001`).
     - Assign any built-in PostScript driver (e.g., **Microsoft → MS Publisher Color Printer** or **HP → HP LaserJet PostScript / Generic PostScript**).
     - Windows sends standard PostScript over USB → `usb_gadget_daemon.py` submits it to CUPS → CUPS renders it properly via `captdriver`/`foo2zjs`/`brlaser` alongside Wi-Fi AirPrint jobs.
   - **Mode B — `AIRPRINT_GADGET_RAW=1` *(Optional for 1-way printers only)*:**
     - Toggle **Mode: Raw Direct (`RAW=1`)** on the Web UI (or edit `/etc/default/airprint-linux`) if you want Windows to use the manufacturer's native driver directly for **unidirectional** printers (HP P1102, Brother, thermal label printers). **Do not use `RAW=1` for bidirectional Canon LBP2900 (CAPT).**
5. **Pin a specific target printer (optional)** in `/etc/default/airprint-linux`:
   ```ini
   AIRPRINT_GADGET_PRINTER=Canon_LBP2900
   AIRPRINT_GADGET_RAW=0
   ```

### 5. Service Management & Configuration

Configuration file: `/etc/default/airprint-linux`
```ini
AIRPRINT_HOST=0.0.0.0
AIRPRINT_PORT=8088
AIRPRINT_MAX_UPLOAD_MB=100
AIRPRINT_AUTO_ADD=1
AIRPRINT_AUTO_UPDATE=1
AIRPRINT_GADGET_PRINTER=
AIRPRINT_GADGET_RAW=0
```

Common `systemd` commands:
```bash
# Check status of all services
sudo systemctl status cups avahi-daemon airprint-webui airprint-usb-gadget

# Restart Web UI after changing /etc/default/airprint-linux
sudo systemctl restart airprint-webui

# Follow live logs
sudo journalctl -u airprint-webui -u cups -f

# Uninstall completely (keeps CUPS configs intact unless purged)
sudo bash uninstall.sh
```

---

## How to Add New Drivers & Extend the Project

AirPrint Linux is modular so you can easily add support for rare, legacy, or proprietary printers and redistribute your customized build.

### Step 1 — Inspect Your Printer's USB & IEEE 1284 Info

Plug the printer into your Linux board and run:
```bash
lsusb
lpinfo -l -v
```
Look for:
- **USB `VID:PID`** (e.g., `04a9:2676` for Canon LBP2900, `03f0:002a` for HP P1102).
- **`device-id`**: `MFG:...;MDL:...;CMD:...;` — the `CMD:` field tells you which language the printer speaks (`CAPT`, `ZJS`, `PCL5E`, `POSTSCRIPT`, `SPL`, `ESCPR`, `TSPL`, `ZPL`, etc.).

### Step 2 — Add a Driver (Choose the Matching Path)

#### Path A — Install an Existing Debian/Ubuntu Driver Package
Search APT for your vendor:
```bash
apt-cache search printer-driver
```
Install it and restart CUPS (`sudo systemctl restart cups`). To include it permanently in the universal installer, add the package name to `DRIVER_PKGS` in [`install.sh`](install.sh) and `Recommends:` in [`scripts/build-deb.sh`](scripts/build-deb.sh).

#### Path B — Add a Standalone `.ppd` or Compile a `.drv` File
Many thermal printers (Xprinter, TSC, Rongta, HPRT, Zebra) and office printers ship a Linux `.ppd` or CUPS `.drv` file:
```bash
# Copy a ready-made .ppd file
sudo mkdir -p /usr/share/cups/model/custom
sudo cp MyPrinter.ppd /usr/share/cups/model/custom/

# Or compile a .drv source into .ppd files using ppdc
sudo ppdc -d /usr/share/cups/model/custom my-printer.drv

# Reload CUPS so the Web UI discovers it immediately
sudo systemctl restart cups
lpinfo -m | grep -i MyPrinter
```

#### Path C — Compile a Custom CUPS Raster Filter (`rasterto*`) from Source
If your printer requires an open-source C/C++ filter from GitHub (for example a regional Canon CAPT fork, Epson `epson-inkjet-printer-escpr2`, Brother driver, or custom thermal filter):

1. Build the filter binary (`rasterto<name>`) and install it into `/usr/lib/cups/filter/` with mode `0755` (owned by `root:root`):
   ```bash
   sudo install -Dm755 rastertomyprinter /usr/lib/cups/filter/rastertomyprinter
   ```
2. Install its `.ppd` (referencing `*cupsFilter: "application/vnd.cups-raster 0 rastertomyprinter"`) into `/usr/share/cups/model/custom/`.
3. Restart CUPS: `sudo systemctl restart cups`.
4. To automate installation for other users, create a script in `scripts/install-<driver>.sh` (modeled after [`scripts/install-captdriver.sh`](scripts/install-captdriver.sh)) and call it from [`install.sh`](install.sh).

### Step 3 — Improve Auto-Matching in the Web UI (Optional)

Open [`app/airprint_server.py`](app/airprint_server.py) and look at `search_drivers(query)`:
```python
if "capt" in hay and "lbp" in query.lower():
    score += 15
if "brlaser" in hay and "brother" in query.lower():
    score += 15
# Add your own driver priority rule here, e.g.:
if "myprinter" in hay and "mybrand" in query.lower():
    score += 15
```

### Step 4 — Customize the Web UI & Repackage

- Frontend assets live in [`app/static/`](app/static/) (`index.html`, `style.css`, `app.js`) — plain HTML/CSS/JS with zero build step required!
- Backend API lives in [`app/airprint_server.py`](app/airprint_server.py).
- Test locally without installing:
  ```bash
  AIRPRINT_PORT=8088 python3 app/airprint_server.py
  ```
- Bump [`VERSION`](VERSION) and rebuild your portable `.deb`:
  ```bash
  bash scripts/build-deb.sh
  ```

---

## Web UI Password Protection & Forgot Password Recovery

By default, the Web UI on port `:8088` is open on your LAN for quick initial setup. You can lock it with a password at any time:

1. Open the **`Password`** tab on the Web UI, enter a new password (min 4 characters), and click **Enable Login Password**.
2. Save the generated **12-character Recovery Code** (`XXXX-XXXX-XXXX`).
3. **AirPrint (`:631`) and AirScan (`/eSCL`) stay unaffected** — phones and computers on the LAN can keep printing and scanning normally.

### Forgot your Web UI password?
- **Option 1 — Directly in the browser:** Click **Forgot password?** on the Sign In screen, enter your **Recovery Code**, and set a new password immediately.
- **Option 2 — Via SSH command line on Linux (`airprint-passwd`):**
  ```bash
  sudo airprint-passwd show              # View login status & recovery code
  sudo airprint-passwd set              # Prompt for a new password and enable login
  sudo airprint-passwd disable           # Unlock Web UI (disable password immediately)
  sudo airprint-passwd enable            # Re-enable login protection
  sudo airprint-passwd regen-code        # Generate a new recovery code
  ```
  *(Auth settings are stored in `/etc/airprint-linux/auth.json` with mode `0600 root:root` and are preserved across online GitHub updates.)*

---

## Project Layout

```text
AirPrint-Linux-Server/
├── README.md                        # English documentation (this file)
├── README.vi.md                     # Vietnamese documentation
├── LICENSE                          # GNU GPL-3.0-or-later
├── VERSION                          # Release version (DD/MM/YYYY)
├── version.json                     # Online GitHub update manifest (checked by Web UI)
├── install.sh                       # Universal 1-command installer
├── uninstall.sh                     # Clean uninstaller
├── app/
│   ├── airprint_server.py           # Zero-dependency Python 3 HTTP/REST/SSE (/events) & Auth server
│   ├── usb_gadget_daemon.py         # /dev/g_printer0 -> CUPS lp bridge daemon
│   └── static/                      # Obsidian Cyber Glass UI (index.html, style.css, app.js, favicon.svg)
├── scripts/
│   ├── configure-cups.sh            # Enables LAN CUPS :631, ReadyPaperSizes, AirPrint & Avahi eSCL
│   ├── airprint-passwd.py           # CLI tool (airprint-passwd) to view/reset/disable Web UI password
│   ├── auto-add-usb-printer.py      # USB Plug-and-Play auto PPD matcher & lpadmin hook
│   ├── install-captdriver.sh        # Native compiler for ValdikSS/captdriver (val) + CUPS USB race patch
│   ├── install-carps.sh             # Native compiler for Canon CARPS (rastertocarps + PPDs)
│   ├── install-canon-ufrii.sh       # Helper for official Canon UFR II / UFRII LT (MF4122, LBP6030...)
│   ├── self-update.py               # GitHub online updater (checks version.json & validates before applying)
│   ├── usb-gadget-bridge.sh         # Configures Linux g_printer OTG gadget module
│   └── build-deb.sh                 # Builds Architecture: all .deb package into dist/
├── udev/
│   └── 99-airprint-usb-autopnp.rules # udev hotplug trigger for automatic USB printer setup
├── systemd/
│   ├── airprint-webui.service       # Web UI daemon unit
│   └── airprint-usb-gadget.service  # Optional USB OTG bridge unit
├── docker/
│   ├── Dockerfile                   # Multi-arch Debian container image
│   ├── docker-compose.yml           # Host-network + USB passthrough stack
│   └── entrypoint.sh                # Container supervisor (dbus, avahi, cups, webui)
└── dist/
    └── airprint-linux_*_all.deb     # Prebuilt portable Debian package
```

---

## License & Upstream References

- Distributed under **GNU GPL-3.0-or-later** ([LICENSE](LICENSE)).
- Built on open-source Linux printing & scanning projects: **OpenPrinting CUPS**, **Avahi**, **SANE (`sane-backends` / `sane-airscan`)**, **[ValdikSS/captdriver](https://github.com/ValdikSS/captdriver/tree/val)** / **[mounaiban/captdriver](https://github.com/mounaiban/captdriver)**, **[ondrej-zary/carps-cups](https://github.com/ondrej-zary/carps-cups)**, **[OpenPrinting/foo2zjs](https://github.com/OpenPrinting/foo2zjs)** (GPL-2.0-or-later), **[Owl-Maintain/brlaser](https://github.com/Owl-Maintain/brlaser)**, **OpenPrinting SpliX**, **Gutenprint**, **HPLIP/HPIJS**, **epson-inkjet-printer-escpr**, **ptouch-driver**, and **dymo-cups-drivers**.
- Companion microcontroller edition ([ESP32s3_N16R8-AirPrint](https://github.com/marion001/ESP32s3_N16R8-AirPrint)):
  - Distributed under **GNU GPL-3.0-or-later** ([LICENSE](https://github.com/marion001/ESP32s3_N16R8-AirPrint/blob/main/LICENSE)).
  - Preserves the MIT license notice of upstream **[ngxson/esp32-usb-to-airprint](https://github.com/ngxson/esp32-usb-to-airprint)** ([LICENSE.upstream-MIT](https://github.com/marion001/ESP32s3_N16R8-AirPrint/blob/main/LICENSE.upstream-MIT)).
  - CAPT / Hi-SCoA derives from **[ValdikSS/captdriver](https://github.com/ValdikSS/captdriver/tree/val)** (`components/capt/UPSTREAM.md`); JBIG / XQX / ZjStream references `components/xqx/UPSTREAM.md` and **OpenPrinting/foo2zjs** (GPL-2.0-or-later).
- Independent open-source project — not affiliated with, endorsed by, or certified by Canon, HP, Brother, Epson, Samsung, or Apple.
