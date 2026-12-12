#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build a portable Architecture: all .deb package (works on arm64, armhf, amd64).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RAW_VER="$(cat "${ROOT}/VERSION" | tr -d '\r\n')"
# Convert DD/MM/YYYY[.-rev] -> YYYY.MM.DD[-rev] for valid Debian package version
if [[ "${RAW_VER}" =~ ^([0-9]{2})/([0-9]{2})/([0-9]{4})([.-]([0-9]+))?$ ]]; then
  DEB_VER="${BASH_REMATCH[3]}.${BASH_REMATCH[2]}.${BASH_REMATCH[1]}"
  [[ -n "${BASH_REMATCH[5]:-}" ]] && DEB_VER="${DEB_VER}-${BASH_REMATCH[5]}"
else
  DEB_VER="1.0.0"
fi

STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
PKG="${STAGE}/airprint-linux_${DEB_VER}_all"

mkdir -p "${PKG}/DEBIAN" \
         "${PKG}/opt/airprint-linux" \
         "${PKG}/etc/systemd/system" \
         "${PKG}/etc/udev/rules.d" \
         "${PKG}/etc/default" \
         "${PKG}/var/lib/airprint-linux/scans"

cp -rf "${ROOT}/app" "${PKG}/opt/airprint-linux/"
cp -rf "${ROOT}/scripts" "${PKG}/opt/airprint-linux/"
find "${PKG}/opt/airprint-linux" -name '__pycache__' -o -name '*.pyc' | xargs -r rm -rf
cp -f "${ROOT}/VERSION" "${PKG}/opt/airprint-linux/VERSION"
chmod 755 "${PKG}/opt/airprint-linux/app/airprint_server.py" \
          "${PKG}/opt/airprint-linux/app/usb_gadget_daemon.py" \
          "${PKG}/opt/airprint-linux/scripts/"*.sh \
          "${PKG}/opt/airprint-linux/scripts/"*.py

cp -f "${ROOT}/systemd/airprint-webui.service" "${PKG}/etc/systemd/system/"
cp -f "${ROOT}/systemd/airprint-usb-gadget.service" "${PKG}/etc/systemd/system/"
cp -f "${ROOT}/udev/99-airprint-usb-autopnp.rules" "${PKG}/etc/udev/rules.d/"

cat >"${PKG}/etc/default/airprint-linux" <<'EOF'
AIRPRINT_HOST=0.0.0.0
AIRPRINT_PORT=8088
AIRPRINT_MAX_UPLOAD_MB=100
AIRPRINT_AUTO_ADD=1
AIRPRINT_RAW9100=1
AIRPRINT_AUTO_UPDATE=1
AIRPRINT_GADGET_PRINTER=
AIRPRINT_GADGET_RAW=0
EOF

cat >"${PKG}/DEBIAN/conffiles" <<'EOF'
/etc/default/airprint-linux
EOF

cat >"${PKG}/DEBIAN/control" <<EOF
Package: airprint-linux
Version: ${DEB_VER}
Section: net
Priority: optional
Architecture: all
Maintainer: Vu Tuyen <https://www.facebook.com/TWFyaW9uMDAx>
Depends: python3, cups, cups-bsd, cups-filters, avahi-daemon, usbutils
Recommends: sane-utils, libsane1, sane-airscan, python3-pil, printer-driver-brlaser, printer-driver-gutenprint, printer-driver-splix, printer-driver-foo2zjs, printer-driver-hpijs, printer-driver-escpr, printer-driver-ptouch, printer-driver-dymo
Description: AirPrint Linux Server — CUPS + AirPrint + SANE/eSCL Scanner + Obsidian Web UI
 Turns any Armbian, Raspberry Pi OS, Debian, or Ubuntu board into a wireless
 AirPrint/IPP print & AirScan/eSCL scan server with USB Plug-and-Play auto-setup,
 bilingual (EN/VI) Obsidian Cyber Glass web console, and optional USB Gadget bridge.
EOF

cat >"${PKG}/DEBIAN/postinst" <<'EOF'
#!/usr/bin/env bash
set -e
ln -sf /opt/airprint-linux/scripts/airprint-passwd.py /usr/local/bin/airprint-passwd
bash /opt/airprint-linux/scripts/configure-cups.sh || true
systemctl daemon-reload || true
systemctl enable --now cups avahi-daemon airprint-webui || true
EOF
chmod 755 "${PKG}/DEBIAN/postinst"

cat >"${PKG}/DEBIAN/prerm" <<'EOF'
#!/usr/bin/env bash
set -e
systemctl stop airprint-webui airprint-usb-gadget 2>/dev/null || true
systemctl disable airprint-webui airprint-usb-gadget 2>/dev/null || true
EOF
chmod 755 "${PKG}/DEBIAN/prerm"

mkdir -p "${ROOT}/dist"
OUT="${ROOT}/dist/airprint-linux_${DEB_VER}_all.deb"
dpkg-deb --build --root-owner-group "${PKG}" "${OUT}"
echo "Built portable package: ${OUT}"
