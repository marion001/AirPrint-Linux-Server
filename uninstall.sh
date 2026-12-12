#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Vui lòng chạy với quyền root: sudo bash uninstall.sh" >&2
  exit 1
fi

systemctl disable --now airprint-webui airprint-usb-gadget 2>/dev/null || true
rm -f /etc/systemd/system/airprint-webui.service /etc/systemd/system/airprint-usb-gadget.service
systemctl daemon-reload
rm -rf /opt/airprint-linux
echo "Đã gỡ bỏ AirPrint Linux Web UI & USB Gadget (giữ nguyên CUPS và các máy in đã cài)."
