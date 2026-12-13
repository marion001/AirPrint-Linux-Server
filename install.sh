#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Universal installer for Armbian, Raspberry Pi OS, Debian, and Ubuntu (arm64/armhf/amd64)
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Vui lòng chạy với quyền root: sudo bash install.sh" >&2
  exit 1
fi

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="/opt/airprint-linux"
PORT="${AIRPRINT_PORT:-8088}"
SKIP_CAPT="${SKIP_CAPT:-0}"
SKIP_CARPS="${SKIP_CARPS:-0}"

echo "=== [1/6] Cập nhật APT & cài CUPS + Avahi AirPrint + Driver đa hãng ==="
export DEBIAN_FRONTEND=noninteractive
apt-get update -y

BASE_PKGS=(
  cups cups-bsd cups-filters cups-client
  avahi-daemon avahi-utils libnss-mdns
  sane-utils libsane1 sane-airscan python3-pil
  usbutils python3 ca-certificates curl
)
DRIVER_PKGS=(
  printer-driver-brlaser
  printer-driver-gutenprint
  printer-driver-splix
  printer-driver-foo2zjs
  printer-driver-hpijs
  printer-driver-escpr
  printer-driver-ptouch
  printer-driver-dymo
  printer-driver-c2esp
  printer-driver-all
)

apt-get install -y "${BASE_PKGS[@]}"
AVAIL_DRIVERS=()
for pkg in "${DRIVER_PKGS[@]}"; do
  if apt-cache show "$pkg" >/dev/null 2>&1; then
    AVAIL_DRIVERS+=("$pkg")
  fi
done
if [[ "${#AVAIL_DRIVERS[@]}" -gt 0 ]]; then
  apt-get install -y "${AVAIL_DRIVERS[@]}" || {
    for pkg in "${AVAIL_DRIVERS[@]}"; do
      apt-get install -y "$pkg" || echo "  (bỏ qua gói không khả dụng: $pkg)"
    done
  }
fi

echo "=== [2/6] Cấu hình CUPS mạng LAN (:631) & Avahi AirPrint ==="
bash "${SRC_DIR}/scripts/configure-cups.sh"

echo "=== [3/6] Cài đặt Canon CAPT (LBP2900/3000/3010) & Canon CARPS (MF3110/3220/3240) ==="
if [[ "${SKIP_CAPT}" != "1" ]]; then
  bash "${SRC_DIR}/scripts/install-captdriver.sh" || echo "Cảnh báo: không thể biên dịch captdriver (vẫn tiếp tục cài Web UI)."
fi
if [[ "${SKIP_CARPS}" != "1" ]]; then
  bash "${SRC_DIR}/scripts/install-carps.sh" || echo "Cảnh báo: không thể biên dịch carps-cups (vẫn tiếp tục cài Web UI)."
fi

echo "=== [4/6] Cài đặt AirPrint Linux Web UI, Scanner & USB Auto-PnP vào ${INSTALL_DIR} ==="
mkdir -p "${INSTALL_DIR}" /var/lib/airprint-linux/scans
cp -rf "${SRC_DIR}/app" "${INSTALL_DIR}/"
cp -rf "${SRC_DIR}/scripts" "${INSTALL_DIR}/"
cp -f "${SRC_DIR}/VERSION" "${INSTALL_DIR}/VERSION"
chmod +x "${INSTALL_DIR}/app/airprint_server.py" "${INSTALL_DIR}/app/usb_gadget_daemon.py"
chmod +x "${INSTALL_DIR}/scripts/"*.sh "${INSTALL_DIR}/scripts/"*.py
ln -sf "${INSTALL_DIR}/scripts/airprint-passwd.py" /usr/local/bin/airprint-passwd

if [[ -f "${SRC_DIR}/udev/99-airprint-usb-autopnp.rules" ]]; then
  mkdir -p /etc/udev/rules.d
  cp -f "${SRC_DIR}/udev/99-airprint-usb-autopnp.rules" /etc/udev/rules.d/99-airprint-usb-autopnp.rules
  udevadm control --reload-rules 2>/dev/null || true
fi

if [[ ! -f /etc/default/airprint-linux ]]; then
  cat >/etc/default/airprint-linux <<EOF
AIRPRINT_HOST=0.0.0.0
AIRPRINT_PORT=${PORT}
AIRPRINT_MAX_UPLOAD_MB=100
AIRPRINT_AUTO_ADD=1
AIRPRINT_RAW9100=1
AIRPRINT_AUTO_UPDATE=1
AIRPRINT_GADGET_PRINTER=
AIRPRINT_GADGET_RAW=0
EOF
else
  grep -q '^AIRPRINT_AUTO_ADD=' /etc/default/airprint-linux || printf '\nAIRPRINT_AUTO_ADD=1\n' >> /etc/default/airprint-linux
  grep -q '^AIRPRINT_RAW9100=' /etc/default/airprint-linux || printf 'AIRPRINT_RAW9100=1\n' >> /etc/default/airprint-linux
  grep -q '^AIRPRINT_AUTO_UPDATE=' /etc/default/airprint-linux || printf 'AIRPRINT_AUTO_UPDATE=1\n' >> /etc/default/airprint-linux
fi

echo "=== [5/6] Cài đặt dịch vụ systemd ==="
cp -f "${SRC_DIR}/systemd/airprint-webui.service" /etc/systemd/system/airprint-webui.service
cp -f "${SRC_DIR}/systemd/airprint-usb-gadget.service" /etc/systemd/system/airprint-usb-gadget.service
systemctl daemon-reload
systemctl enable --now cups avahi-daemon
systemctl enable airprint-webui
systemctl restart airprint-webui

echo "=== [6/6] Hoàn tất! ==="
IP="$(hostname -I | awk '{print $1}')"
echo "------------------------------------------------------------"
echo " AirPrint Linux đã sẵn sàng!"
echo "  • Web UI Obsidian : http://${IP}:${PORT}"
echo "  • CUPS Admin/IPP  : http://${IP}:631"
echo "  • USB Gadget OTG  : systemctl enable --now airprint-usb-gadget (tùy chọn)"
echo "------------------------------------------------------------"
