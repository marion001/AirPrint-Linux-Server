#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Vui lòng chạy với quyền root: sudo bash uninstall.sh" >&2
  exit 1
fi

systemctl disable --now airprint-webui airprint-usb-gadget 2>/dev/null || true
rm -f /etc/systemd/system/airprint-webui.service /etc/systemd/system/airprint-usb-gadget.service
rm -f /etc/udev/rules.d/99-airprint-usb-autopnp.rules /etc/avahi/services/airprint-escl.service
udevadm control --reload-rules 2>/dev/null || true
systemctl daemon-reload
rm -rf /opt/airprint-linux
echo "Uninstalled AirPrint Linux Server Web UI, USB Auto-PnP & USB Gadget (CUPS queues preserved)."
