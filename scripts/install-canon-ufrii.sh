#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Helper to install Canon's official Linux UFR II / UFRII LT driver (cnrdrvcups-ufr2)
# Supports arm64 (Armbian / Raspberry Pi 64-bit) and amd64 (x86_64 PCs).
# Covers Canon imageCLASS / i-SENSYS MF4122 (MF4100 series, 04a9:26a3), MF3010,
# MF4410, MF4720, MF244dw, LBP6030, LBP6230dn, LBP151dw, and dozens of UFR II models.
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Please run as root: sudo bash $0 <path-to-linux-UFRII-drv.tar.gz|.deb>" >&2
  exit 1
fi

ARCH="$(dpkg --print-architecture)"
case "${ARCH}" in
  arm64) CANON_DIR="ARM64/Debian" ;;
  amd64) CANON_DIR="x64/Debian" ;;
  armhf) CANON_DIR="ARM/Debian" ;;
  *)
    echo "Unsupported CPU architecture for Canon UFR II binaries: ${ARCH}" >&2
    exit 1
    ;;
esac

if [[ $# -lt 1 ]]; then
  cat <<EOF
Canon UFR II / UFRII LT Driver Installer Helper (Detected arch: ${ARCH})
========================================================================
Canon's UFR II / UFRII LT binaries are proprietary and cannot be bundled
directly inside this GPL repository. Install them in 2 simple steps:

1. Download "UFR II/UFRII LT Printer Driver for Linux" (.tar.gz) from
   Canon's official support website (for MF4122, search "MF4122 Linux UFRII"
   or "Canon UFR II/UFRII LT Printer Driver for Linux v6.x"):
   https://www.canon-europe.com/support/  (or https://vn.canon/en/support)

2. Copy the downloaded .tar.gz (or ${CANON_DIR}/*.deb) onto this Linux host
   and run:
     sudo bash /opt/airprint-linux/scripts/install-canon-ufrii.sh /path/to/linux-UFRII-drv-*.tar.gz

Note for Canon imageCLASS MF4122 (04a9:26a3):
  • Scanning works OUT OF THE BOX via SANE (sane-pixma) — no Canon driver needed!
  • Once UFR II is installed, AirPrint Linux auto-matches MF4122 -> CNRCUPSMF4100*.ppd.
EOF
  exit 0
fi

INPUT="$1"
if [[ ! -e "${INPUT}" ]]; then
  echo "File or directory not found: ${INPUT}" >&2
  exit 1
fi

export DEBIAN_FRONTEND=noninteractive
TMP=""
cleanup() { [[ -n "${TMP}" ]] && rm -rf "${TMP}"; }
trap cleanup EXIT

DEB_LIST=()
if [[ -f "${INPUT}" && "${INPUT}" == *.deb ]]; then
  DEB_LIST=("${INPUT}")
else
  WORK="${INPUT}"
  if [[ -f "${INPUT}" ]]; then
    TMP="$(mktemp -d)"
    tar -xf "${INPUT}" -C "${TMP}"
    WORK="${TMP}"
  fi
  # Prefer architecture-specific Debian folder inside Canon archive
  FOUND_DIR="$(find "${WORK}" -type d -path "*/${CANON_DIR}" | head -n 1 || true)"
  if [[ -n "${FOUND_DIR}" ]]; then
    mapfile -t DEB_LIST < <(find "${FOUND_DIR}" -maxdepth 2 -type f -name '*.deb' | sort)
  fi
  if [[ "${#DEB_LIST[@]}" -eq 0 ]]; then
    mapfile -t DEB_LIST < <(find "${WORK}" -type f -name "*_${ARCH}.deb" | sort)
  fi
fi

if [[ "${#DEB_LIST[@]}" -eq 0 ]]; then
  echo "No ${ARCH} .deb packages found inside ${INPUT} (expected ${CANON_DIR}/*.deb)." >&2
  exit 1
fi

echo "Installing Canon UFR II / UFRII LT packages for ${ARCH}:"
printf '  • %s\n' "${DEB_LIST[@]}"
apt-get update -y
apt-get install -y "${DEB_LIST[@]}"

systemctl restart cups 2>/dev/null || true
sleep 2

echo "Installed Canon UFR II PPDs (sample):"
lpinfo -m | grep -iE 'mf4100|mf412|cnrcups|ufr' | head -n 12 || true

if [[ -x /opt/airprint-linux/scripts/auto-add-usb-printer.py ]]; then
  echo "Running USB Auto-PnP to register attached Canon printers..."
  python3 /opt/airprint-linux/scripts/auto-add-usb-printer.py --force --delay 1 || true
fi
echo "Canon UFR II / UFRII LT installation complete!"
