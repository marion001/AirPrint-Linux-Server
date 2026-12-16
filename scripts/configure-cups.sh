#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Configure CUPS for LAN access, AirPrint (Avahi/DNS-SD), and safe USB quirks.
set -euo pipefail

if [[ ! -f /etc/cups/cupsd.conf.bak.airprint && -f /etc/cups/cupsd.conf ]]; then
  cp /etc/cups/cupsd.conf /etc/cups/cupsd.conf.bak.airprint
fi

# Enable CUPS remote access & sharing cleanly via cupsctl (non-destructive)
systemctl enable --now cups >/dev/null 2>&1 || true
sleep 1
cupsctl --remote-admin --remote-any --share-printers --user-cancel-any 2>/dev/null || true

# Ensure Port 631 listens on all interfaces, ServerAlias * is allowed,
# and advertise full ISO/US/Envelope/Photo paper sizes to AirPrint clients (iOS/macOS/Android)
echo "a4" > /etc/papersize
if [[ -f /etc/cups/cupsd.conf ]]; then
  if ! grep -q '^ServerAlias \*' /etc/cups/cupsd.conf; then
    printf '\nServerAlias *\n' >> /etc/cups/cupsd.conf
  fi
  sed -i 's/^Listen localhost:631/Port 631/' /etc/cups/cupsd.conf
  sed -i '/^DefaultPaperSize/Id' /etc/cups/cupsd.conf
  sed -i '/^ReadyPaperSizes/Id' /etc/cups/cupsd.conf
  sed -i '/^MaxLogSize/Id' /etc/cups/cupsd.conf
  printf '\nMaxLogSize 2m\nDefaultPaperSize A4\nReadyPaperSizes A4,A5,A6,A3,B4,B5,ISOB5,B6,ISOB6,Letter,Legal,Executive,Folio,Statement,8x10,Postcard,4x6,5x7,EnvDL,EnvC5,EnvC6,C6,Env10,EnvMonarch\n' >> /etc/cups/cupsd.conf
fi
rm -f /var/cache/cups/*.data /var/cache/cups/*.ipp 2>/dev/null || true

# Ensure AirPrint MIME types exist so iOS/macOS discover CUPS printers as AirPrint
mkdir -p /etc/cups
cat >/etc/cups/airprint.types <<'EOF'
image/urf urf string(0,UNIRAST<00>)
EOF
cat >/etc/cups/airprint.convs <<'EOF'
image/urf application/vnd.cups-pdf 100 -
EOF

# Add Canon CAPT USB quirks: keep bidirectional back-channel active for rastertocapt!
# NEVER set `unidir` here — captdriver requires USB Bulk IN replies (e.g. A1 A1 04 00).
mkdir -p /usr/share/cups/usb
cat >/usr/share/cups/usb/99-airprint-capt.quirks <<'EOF'
# Canon CAPT laser printers (LBP2900/3000/3010/3100/3300/6000/6020)
0x04a9 0x2676 no-reattach
0x04a9 0x266a no-reattach
0x04a9 0x267e no-reattach
0x04a9 0x26da no-reattach
0x04a9 0x26db no-reattach
0x04a9 0x26b9 no-reattach
0x04a9 0x271a no-reattach
0x04a9 0x2771 no-reattach
EOF

# Advertise AirScan / eSCL scanner service over Avahi mDNS (_uscan._tcp)
PORT="${AIRPRINT_PORT:-8088}"
if [[ -f /etc/default/airprint-linux ]]; then
  P_CONF="$(grep -E '^AIRPRINT_PORT=' /etc/default/airprint-linux | tail -n1 | cut -d= -f2 | tr -d ' "\r')"
  [[ -n "${P_CONF}" ]] && PORT="${P_CONF}"
fi
mkdir -p /etc/avahi/services
cat >/etc/avahi/services/airprint-escl.service <<EOF
<?xml version="1.0" standalone='no'?>
<!DOCTYPE service-group SYSTEM "avahi-service.dtd">
<service-group>
  <name replace-wildcards="yes">AirPrint Linux Scanner on %h</name>
  <service>
    <type>_uscan._tcp</type>
    <port>${PORT}</port>
    <txt-record>txtvers=1</txt-record>
    <txt-record>vers=2.63</txt-record>
    <txt-record>rs=eSCL</txt-record>
    <txt-record>ty=AirPrint Linux Scanner</txt-record>
    <txt-record>pdl=application/pdf,image/jpeg</txt-record>
    <txt-record>cs=color,grayscale</txt-record>
    <txt-record>is=platen</txt-record>
    <txt-record>duplex=F</txt-record>
  </service>
</service-group>
EOF

# Reload udev rules if USB Plug-and-Play rule is installed
if command -v udevadm >/dev/null 2>&1; then
  udevadm control --reload-rules 2>/dev/null || true
fi

# Enable Avahi reflector-free mDNS discovery
systemctl enable --now avahi-daemon >/dev/null 2>&1 || true
systemctl restart cups avahi-daemon || true
echo "CUPS (:631), Avahi AirPrint & AirScan eSCL (:${PORT}) đã cấu hình xong."
