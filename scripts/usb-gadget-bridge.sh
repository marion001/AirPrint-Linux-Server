#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Activate Linux USB Printer Gadget (g_printer) on any board exposing /sys/class/udc/*
set -euo pipefail

UDC="$(ls /sys/class/udc 2>/dev/null | head -n 1 || true)"
if [[ -z "${UDC}" ]]; then
  echo "Không tìm thấy bộ điều khiển USB OTG (UDC) trong /sys/class/udc trên board này." >&2
  exit 1
fi

PRINTER_NAME="${AIRPRINT_GADGET_NAME:-AirPrint-Linux-USB-Bridge}"
IEEE_ID="MFG:AirPrintLinux;MDL:${PRINTER_NAME};CMD:POSTSCRIPT,PCL,PDF;CLS:PRINTER;"

modprobe -r g_printer 2>/dev/null || true
modprobe g_printer \
  idVendor=0x0525 \
  idProduct=0xa4a8 \
  iManufacturer="AirPrint Linux" \
  iProduct="${PRINTER_NAME}" \
  iSerialNumber="$(cat /etc/machine-id 2>/dev/null | cut -c1-12 || echo ARMBIAN001)" \
  iPNPstring="${IEEE_ID}"

for _ in $(seq 1 20); do
  [[ -e /dev/g_printer0 ]] && break
  sleep 0.25
done

if [[ ! -e /dev/g_printer0 ]]; then
  echo "Đã nạp g_printer nhưng chưa thấy /dev/g_printer0 (kiểm tra chế độ OTG trên Device Tree)." >&2
  exit 1
fi

chmod 660 /dev/g_printer0
echo "USB Printer Gadget sẵn sàng trên UDC=${UDC} -> /dev/g_printer0"
exec /usr/bin/python3 /opt/airprint-linux/app/usb_gadget_daemon.py
