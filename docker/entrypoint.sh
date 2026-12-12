#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/dbus /run/cups
rm -f /run/dbus/pid /run/avahi-daemon/pid
dbus-daemon --system --fork || true
avahi-daemon --daemonize --no-chroot || true

# Ensure CUPS listens on all interfaces
if [[ -f /etc/cups/cupsd.conf ]]; then
  sed -i 's/^Listen localhost:631/Port 631/' /etc/cups/cupsd.conf
  grep -q '^ServerAlias \*' /etc/cups/cupsd.conf || printf '\nServerAlias *\n' >> /etc/cups/cupsd.conf
fi
cupsd
sleep 1
cupsctl --remote-admin --remote-any --share-printers --user-cancel-any 2>/dev/null || true

exec /usr/bin/python3 /opt/airprint-linux/app/airprint_server.py
