#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build & install ValdikSS/captdriver (branch `val` — LBP2900/3000/6000 streaming fix)
# natively on any Linux architecture (arm64/armhf/amd64), and optionally patch CUPS < 2.4.17
# USB backend against the DRAIN_OUTPUT 1-second select() race condition (OpenPrinting/cups#1461).
set -euo pipefail

FORCE="${FORCE_CAPT_REBUILD:-0}"
export DEBIAN_FRONTEND=noninteractive

if [[ "${FORCE}" != "1" ]] && [[ -x /usr/lib/cups/filter/rastertocapt ]] && \
   grep -q 'captDarkness' /usr/share/cups/model/captdriver/CanonLBP-2900-3000.ppd 2>/dev/null; then
  echo "ValdikSS captdriver (val) đã được cài đặt sẵn — bỏ qua biên dịch lại."
else
  apt-get install -y git build-essential autoconf automake libcups2-dev libcupsimage2-dev cups-ppdc || \
    apt-get install -y git build-essential autoconf automake libcups2-dev cups-ppdc

  TMP="$(mktemp -d)"
  trap 'rm -rf "$TMP"' EXIT

  git clone --depth 1 --branch val https://github.com/ValdikSS/captdriver.git "$TMP/captdriver" || \
    git clone --depth 1 https://github.com/mounaiban/captdriver.git "$TMP/captdriver"

  cd "$TMP/captdriver"
  # Patch ValdikSS prn_lbp2900.c: prevent infinite hang in page_epilogue when printer is jammed/cover-open/not-ready,
  # and emit standard CUPS STATE: +media-jam-error / +cover-open-error / +toner-empty-error alerts.
  python3 - <<'PYEOF'
from pathlib import Path
p = Path("src/prn_lbp2900.c")
if p.is_file():
    s = p.read_text("utf-8")
    old = """\t\tstatus = lbp2900_get_status(state->ops);
\t\tif (status->page_decoding != pipage) {
\t\t\t/* Start not yet confirmed — poll until Start==pipage exact match (spec §3.3) */
\t\t\tdo {
\t\t\t\tusleep(100000);
\t\t\t\tstatus = lbp2900_get_status(state->ops);
\t\t\t} while (status->page_decoding != pipage);
\t\t}"""
    new = """\t\tstatus = capt_get_xstatus_only();
\t\tif (status->page_decoding != pipage) {
\t\t\t/* Poll GetExtendedStatus with hardware fault detection & bounded timeout */
\t\t\tint wait_polls = 0;
\t\t\tdo {
\t\t\t\tuint16_t eng = status->xstat_eng;
\t\t\t\tif (eng & CAPT_ENG_JAM) {
\t\t\t\t\tfprintf(stderr, "STATE: +media-jam-error\\nERROR: CAPT: Paper jam detected (Eng=0x%04x)\\n", eng);
\t\t\t\t\texit(1);
\t\t\t\t}
\t\t\t\tif (eng & CAPT_ENG_DOOR_OPEN) {
\t\t\t\t\tfprintf(stderr, "STATE: +cover-open-error\\nERROR: CAPT: Printer cover open (Eng=0x%04x)\\n", eng);
\t\t\t\t\texit(1);
\t\t\t\t}
\t\t\t\tif (eng & CAPT_ENG_NO_CARTRIDGE) {
\t\t\t\t\tfprintf(stderr, "STATE: +toner-empty-error\\nERROR: CAPT: No toner cartridge (Eng=0x%04x)\\n", eng);
\t\t\t\t\texit(1);
\t\t\t\t}
\t\t\t\tif (eng & CAPT_ENG_SERVICE_CALL) {
\t\t\t\t\tfprintf(stderr, "STATE: +other-error\\nERROR: CAPT: Printer hardware fault (Eng=0x%04x)\\n", eng);
\t\t\t\t\texit(1);
\t\t\t\t}
\t\t\t\tif (++wait_polls > 150) {
\t\t\t\t\tfprintf(stderr, "ERROR: CAPT: Timeout waiting for printer page_decoding=%u (got %u, Bas=0x%04x, Eng=0x%04x)\\n",
\t\t\t\t\t\tpipage, status->page_decoding, status->status[0], eng);
\t\t\t\t\texit(1);
\t\t\t\t}
\t\t\t\tusleep(100000);
\t\t\t\tstatus = capt_get_xstatus_only();
\t\t\t} while (status->page_decoding != pipage);
\t\t}"""
    if old in s:
        p.write_text(s.replace(old, new, 1), "utf-8")
        print("Patched prn_lbp2900.c with hardware fault & timeout reporting")
PYEOF
  autoreconf -fi
  ./configure --prefix=/usr
  make -j"$(nproc)"
  make ppd || true
  install -Dm755 src/rastertocapt /usr/lib/cups/filter/rastertocapt

  mkdir -p /usr/share/cups/model/captdriver
  rm -f /usr/share/cups/model/captdriver/*.ppd
  find . -type f -name '*.ppd' -exec cp -f {} /usr/share/cups/model/captdriver/ \;
  find src -type f -name '*.drv' -exec ppdc -d /usr/share/cups/model/captdriver {} \; 2>/dev/null || true
  echo "Đã biên dịch & cài đặt ValdikSS captdriver (val) thành công!"
fi

# Patch CUPS USB backend if installed CUPS < 2.4.17 (fixes OpenPrinting/cups#1461 DRAIN_OUTPUT stall)
CUPS_VER="$(dpkg-query -W -f='${Version}' cups 2>/dev/null | cut -d- -f1 || true)"
if [[ -n "${CUPS_VER}" ]] && dpkg --compare-versions "${CUPS_VER}" lt "2.4.17" && [[ ! -f /usr/lib/cups/backend/usb.orig ]]; then
  echo "Phát hiện CUPS ${CUPS_VER} (< 2.4.17): đang biên dịch bản vá chống race condition CUPS USB backend (cups#1461)..."
  apt-get install -y curl pkg-config libusb-1.0-0-dev zlib1g-dev patch || true
  TMP_USB="$(mktemp -d)"
  (
    cd "${TMP_USB}"
    if curl -fsSL "https://github.com/OpenPrinting/cups/archive/refs/tags/v${CUPS_VER}.tar.gz" | tar -xz && \
       cd "cups-${CUPS_VER}" && \
       curl -fsSL "https://github.com/OpenPrinting/cups/commit/ca92bf7fcf18e6e055c63ff701934b5d74b5d80d.patch" -o anti-race.patch && \
       patch -p1 -i anti-race.patch && \
       ./configure --prefix=/usr --sysconfdir=/etc --localstatedir=/var --with-tls=no --enable-libusb --disable-gssapi --disable-dbus && \
       make -C cups -j"$(nproc)" && \
       make -C backend usb -j"$(nproc)"; then
      cp -a /usr/lib/cups/backend/usb /usr/lib/cups/backend/usb.orig
      install -m 0744 -o root -g root backend/usb /usr/lib/cups/backend/usb
      echo "Đã cài đặt bản vá CUPS USB backend (OpenPrinting/cups#1461)!"
    else
      echo "Cảnh báo: không thể tự biên dịch bản vá CUPS USB backend cho phiên bản ${CUPS_VER}, giữ nguyên bản gốc."
    fi
  )
  rm -rf "${TMP_USB}"
fi

systemctl restart cups || true
