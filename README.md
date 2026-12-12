# AirPrint Linux (Armbian / Raspberry Pi / Debian / Ubuntu)

**Language:** **English** | [Tiếng Việt](README.vi.md)

Turn any **Armbian** board (Amlogic S905W/S905X TV Box, Orange Pi, NanoPi, Banana Pi, Rockchip RK3318/RK3566, Allwinner H3/H6), **Raspberry Pi**, or **Debian / Ubuntu** PC (`arm64`, `armhf`, `amd64`) into a complete **multi-printer AirPrint / IPP Wireless Print Server**.

Includes **CUPS + Avahi AirPrint/mDNS**, **USB Plug-and-Play auto-setup (`udev`)**, **SANE Document Scanner + Wireless AirScan (`eSCL`) + 1-Click Photocopy**, a curated stack of **open-source multi-vendor printer drivers** (Canon CAPT, HP `foo2zjs`/`hpijs`, Brother `brlaser`, Samsung/Xerox `SpliX`, Epson `ESC/P-R`, `Gutenprint`, Brother `P-Touch`/`QL`, `DYMO`, `IPP Everywhere`, `Raw Queue`), a lightweight **bilingual (EN/VI) Obsidian Cyber Glass Web UI** on port `:8088`, and an optional **Linux USB Printer Gadget (`g_printer`) bridge** so you can print via **Wi-Fi AirPrint and direct PC USB simultaneously**.

- **Author & Maintainer:** [Vũ Tuyển](https://www.facebook.com/TWFyaW9uMDAx)
- **Version:** `12/12/2026`
- **License:** GNU GPL-3.0-or-later ([LICENSE](LICENSE))
- **Ultra-compact ESP32-S3 microcontroller edition (no Linux required):** https://github.com/marion001/ESP32s3_N16R8-AirPrint

```text
  iOS / macOS / Windows / Android / Browser           Direct PC USB Cable (Optional)
                 │  Wi-Fi / LAN (mDNS + IPP :631 + Web :8088)         │
                 ▼                                                    ▼
      ┌─────────────────────────────────────────────────────────────────────┐
      │                Armbian / Raspberry Pi / Linux SBC                   │
      │  • Obsidian Cyber Glass Web UI (:8088, pure Python 3, ~15 MB RAM)   │
      │  • CUPS 2.4+ Spooler (:631) + Avahi AirPrint / Bonjour              │
      │  • Open-Source Drivers: captdriver, foo2zjs, brlaser, splix, ...    │
      │  • Optional USB OTG Gadget (/dev/g_printer0 → CUPS lp bridge)       │
      └─────────────────────────────────────────────────────────────────────┘
                 │  USB Host Ports (1–4+ printers via USB Hub)
                 ▼
      Canon LBP2900 / HP P1102 / Brother HL / Epson / Thermal Label Printers
```

---

## Key Features

- **Ultra-lightweight & Cross-Architecture (`Architecture: all`):** Pure **Python 3 standard library** backend (~15 MB RAM, zero Node.js / pip / external Python dependencies; fully compatible with Python 3.10–3.13 including Debian Trixie).
- **Multi-Printer Hub:** Attach multiple USB printers (directly or via a powered USB hub) to a single board and share all of them over AirPrint & IPP simultaneously.
- **USB Plug-and-Play Auto-Setup (`udev`):** Plug in any supported USB printer and `99-airprint-usb-autopnp.rules` + `auto-add-usb-printer.py` automatically detects the device, picks the highest-scoring open-source PPD (`captdriver`, `foo2zjs`, `brlaser`, `splix`, `gutenprint`, `ptouch`, `dymo`, `everywhere`, `raw`), creates a shared CUPS queue, and advertises it on AirPrint with zero clicks (toggleable via `AIRPRINT_AUTO_ADD=1/0`).
- **Wireless Document Scanner & 1-Click Photocopy (SANE + AirScan eSCL):**
  - Scan from any USB or network multifunction printer/scanner supported by **SANE** (`sane-utils` + `sane-airscan`) directly in the browser to **JPEG, PNG, or PDF** at `75 / 150 / 300 / 600 DPI` (Color / Grayscale / B&W, Flatbed or ADF).
  - **1-Click Photocopy:** Scan a page and automatically forward it straight to any configured printer.
  - **Built-in AirScan (eSCL) server** at `http://<SERVER-IP>:8088/eSCL` advertised via Avahi (`_uscan._tcp`) so **macOS Image Capture, Windows Scan, and Mopria/iOS** can scan wirelessly too.
- **Bilingual Obsidian Cyber Glass Web UI on Port `:8088`** *(English default + instant `EN | VI` switcher; never conflicts with existing `apache2:80`, `nginx:80`, or `:5000` services)*:
  - Drag-and-drop printing for **PDF, JPG, PNG, WebP, and TXT** files.
  - Full print job control: target printer, copies, media size (`A4`, `A5`, `A6`, `B5`, `Letter`, `Legal`, Envelopes, `100×150 mm` shipping labels, `80 mm` / `58 mm` thermal receipts), **auto or manual duplex (All / Odd / Even / Reverse order)**, **N-up (1 / 2 / 4 / 6 / 9 pages per sheet)**, orientation, and color/grayscale mode.
  - **2-Sided ID Card Composer (ID-1 `85.6 × 54 mm`):** Upload front & back photos, arrange at true physical scale on A4 in the browser, and print with one click.
  - **One-click IPP URL copy** (works over plain HTTP LAN as well as HTTPS) for Windows setup.
  - Live hardware telemetry (CPU temperature, RAM, disk, uptime, `lsusb`, systemd service health, and live `journalctl` logs).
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

Because AirPrint Linux runs the full native CUPS filter pipeline on Linux, it supports **thousands of USB and network printers** out of the box through these open-source driver packages:

| Driver Stack | Package / Source | Protocol | Supported Brands & Representative Models |
|---|---|---|---|
| **Canon CAPT (`captdriver`)** | Built natively from `mounaiban/captdriver` (`rastertocapt` + `canon-lbp.drv`) | CAPT / Hi-SCoA | **Canon Laser Shot / i-SENSYS:** `LBP2900`, `LBP2900B`, `LBP3000`, `LBP3010`, `LBP3018`, `LBP3050` *(see [Extending Drivers](#how-to-add-new-drivers--extend-the-project) for additional CAPT forks like `LBP3100`/`LBP6000`)* |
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
sudo apt install -y ./dist/airprint-linux_2026.12.12_all.deb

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

### 2. Plug-and-Play USB Printers & Manual Setup

- **Automatic (Plug & Play — default):** Simply plug your USB printer into the Armbian / Linux board and power it on. Within ~3 seconds, `udev` runs `auto-add-usb-printer.py`, selects the best open-source PPD (`CanonLBP-2900-3000.ppd`, `HP-LaserJet_Pro_P1102.ppd`, `brlaser`, `splix`, etc.), and shares it via **AirPrint** and **IPP** automatically.
- **Manual / Network Printers:** Open `http://<SERVER-IP>:8088` → click **Add Printer** → **Scan Devices** → choose a device, search/pick a custom PPD, set a queue name, and click **Add Printer & Share via AirPrint**.

### 3. Print & Scan from Client Devices

- **iPhone / iPad / macOS (AirPrint & AirScan):** Open any document/photo → **Share → Print** for printing, or open **Image Capture / Printers & Scanners** on macOS to scan wirelessly via AirScan (`_uscan._tcp`).
- **Android (Mopria / Default Print Service):** Settings → Connected devices → Printing → Default Print Service detects shared printers on the same Wi-Fi LAN.
- **Windows 10 / 11:** Click **Copy IPP** on the Web UI to copy `http://<SERVER-IP>:631/printers/<QueueName>` → **Settings → Bluetooth & devices → Printers & scanners → Add manually → Select a shared printer by name** → paste the IPP URL (uses built-in *Microsoft IPP Class Driver*).
- **Any Browser (`EN | VI` toggle in top bar):** Drag & drop PDF/images onto `http://<SERVER-IP>:8088` to print, or open the **Scan & Copy** tab to scan to JPEG/PNG/PDF and run **1-Click Photocopy**.

### 4. Simultaneous USB + Wi-Fi Printing (Linux USB Printer Gadget)

If your SBC has a USB OTG port with a Linux Device Controller (check with `ls /sys/class/udc`, e.g., `c9100000.usb` on Amlogic S905W):

```bash
# Enable the virtual USB printer gadget (/dev/g_printer0 -> CUPS queue)
sudo systemctl enable --now airprint-usb-gadget
```

- Connect the board's **USB Host** port to the physical printer.
- Connect the board's **USB OTG** port to your PC — Windows/Linux sees a standard USB printer (`AirPrint Linux USB Bridge`).
- Both USB print jobs from the PC and Wi-Fi AirPrint jobs enter the same CUPS spooler cleanly without USB contention.
- To pin the gadget to a specific CUPS printer or switch to raw pass-through, edit `/etc/default/airprint-linux`:
  ```ini
  AIRPRINT_GADGET_PRINTER=Canon_LBP2900
  AIRPRINT_GADGET_RAW=0   # Set to 1 if Windows sends printer-native data (e.g., Canon CAPT / thermal raw)
  ```

### 5. Service Management & Configuration

Configuration file: `/etc/default/airprint-linux`
```ini
AIRPRINT_HOST=0.0.0.0
AIRPRINT_PORT=8088
AIRPRINT_MAX_UPLOAD_MB=100
AIRPRINT_AUTO_ADD=1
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

## Project Layout

```text
AirPrint-Linux-Server/
├── README.md                        # English documentation (this file)
├── README.vi.md                     # Vietnamese documentation
├── LICENSE                          # GNU GPL-3.0-or-later
├── VERSION                          # Release version (DD/MM/YYYY)
├── install.sh                       # Universal 1-command installer
├── uninstall.sh                     # Clean uninstaller
├── app/
│   ├── airprint_server.py           # Zero-dependency Python 3 HTTP/REST API & Web UI server
│   ├── usb_gadget_daemon.py         # /dev/g_printer0 -> CUPS lp bridge daemon
│   └── static/                      # Obsidian Cyber Glass UI (index.html, style.css, app.js)
├── scripts/
│   ├── configure-cups.sh            # Enables LAN CUPS :631, AirPrint & Avahi eSCL
│   ├── auto-add-usb-printer.py      # USB Plug-and-Play auto PPD matcher & lpadmin hook
│   ├── install-captdriver.sh        # Native compiler for Canon CAPT (rastertocapt + PPDs)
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

## License & Credits

- Released under **GNU GPL-3.0-or-later** ([LICENSE](LICENSE)).
- Powered by open-source Linux printing projects: **OpenPrinting CUPS**, **Avahi**, **captdriver**, **foo2zjs**, **brlaser**, **SpliX**, **Gutenprint**, **HPLIP/HPIJS**, **epson-inkjet-printer-escpr**, **ptouch-driver**, and **dymo-cups-drivers**.
- Independent community project — not affiliated with or endorsed by Canon, HP, Brother, Epson, Samsung, or Apple.
