#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build & install ValdikSS/captdriver (branch `val` — LBP2900/3000/6000 streaming fix)
# natively on any Linux architecture (arm64/armhf/amd64), and optionally patch CUPS < 2.4.17
# USB backend against the DRAIN_OUTPUT 1-second select() race condition (OpenPrinting/cups#1461).
set -euo pipefail

FORCE="${FORCE_CAPT_REBUILD:-0}"
CAPT_PATCH_REV="2026.12.16-2"
STAMP_FILE="/var/lib/airprint-linux/captdriver.patchver"
export DEBIAN_FRONTEND=noninteractive

if [[ "${FORCE}" != "1" ]] && [[ -x /usr/lib/cups/filter/rastertocapt ]] && \
   [[ "$(cat "${STAMP_FILE}" 2>/dev/null || true)" == "${CAPT_PATCH_REV}" ]] && \
   grep -q 'captDarkness' /usr/share/cups/model/captdriver/CanonLBP-2900-3000.ppd 2>/dev/null; then
  echo "ValdikSS captdriver (val, patch ${CAPT_PATCH_REV}) đã được cài đặt sẵn — bỏ qua biên dịch lại."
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
        s = s.replace(old, new, 1)
        print("Patched prn_lbp2900.c with hardware fault & timeout reporting")

    # Patch capt_reserve_unit(): recover from ReserveUnit 0x8c (stale JobID reservation)
    # by persisting the last JobID in /tmp/capt_last_jobid and issuing CAPT_RELEASE_UNIT
    # before GoOffline/ClearError/GoOnline, and bound GoOffline wait to 15 polls (1.5s).
    old_res = """static uint16_t capt_reserve_unit(struct printer_state_s *state)
{
\tuint8_t buf[8];
\tsize_t size = sizeof(buf);

\tcapt_sendrecv(CAPT_RESERVE_UNIT, magicbuf_0, ARRAY_SIZE(magicbuf_0), buf, &size);

\tif (size >= 1 && (buf[0] & 0x80)) {
\t\tfprintf(stderr, "DEBUG: CAPT: ReserveUnit error flag 0x%02x — clearing and retrying\\n",
\t\t\tbuf[0]);

\t\t/* Go offline first if not already offline */
\t\tconst struct capt_status_s *status = lbp2900_get_status(state->ops);
\t\tif (!FLAG(status, CAPT_FL_OFFLINE)) {
\t\t\tcapt_sendrecv(CAPT_GO_OFFLINE, lbp3000_job_init, ARRAY_SIZE(lbp3000_job_init), NULL, 0);
\t\t\tfor (int i = 0; i < 50; i++) {
\t\t\t\tstatus = lbp2900_get_status(state->ops);
\t\t\t\tif (FLAG(status, CAPT_FL_OFFLINE))
\t\t\t\t\tbreak;
\t\t\t\tusleep(100000);
\t\t\t}
\t\t}
\t\tcapt_sendrecv(CAPT_DISCARD_DATA, NULL, 0, NULL, 0);
\t\tcapt_sendrecv(CAPT_CLEAR_MIS_PRINT, NULL, 0, NULL, 0);
\t\tcapt_sendrecv(CAPT_CLEAR_ERROR, NULL, 0, NULL, 0);
\t\tcapt_sendrecv(CAPT_GO_ONLINE, magicbuf_linux_online, ARRAY_SIZE(magicbuf_linux_online), NULL, 0);
\t\tlbp2900_wait_ready(state->ops);

\t\t/* Retry */
\t\tsize = sizeof(buf);
\t\tcapt_sendrecv(CAPT_RESERVE_UNIT, magicbuf_0, ARRAY_SIZE(magicbuf_0), buf, &size);
\t\tif (size >= 1 && (buf[0] & 0x80)) {
\t\t\tfprintf(stderr, "ERROR: CAPT: ReserveUnit failed (0x%02x) after error recovery — aborting\\n",
\t\t\t\tbuf[0]);
\t\t\texit(1);
\t\t}
\t}

\treturn (size >= 4) ? WORD(buf[2], buf[3]) : 0;
}"""
    new_res = """static uint16_t capt_load_last_jobid(void)
{
\tFILE *f = fopen("/tmp/capt_last_jobid", "r");
\tif (!f) return 0;
\tunsigned id = 0;
\tif (fscanf(f, "%u", &id) != 1) id = 0;
\tfclose(f);
\treturn (uint16_t)(id & 0xFFFFu);
}

static void capt_save_last_jobid(uint16_t id)
{
\tFILE *f = fopen("/tmp/capt_last_jobid", "w");
\tif (!f) return;
\tfprintf(f, "%u\\n", (unsigned)id);
\tfclose(f);
}

static void capt_try_release_id(uint16_t old_id)
{
\tuint8_t jbuf[2] = { LO(old_id), HI(old_id) };
\tuint8_t rbuf[8];
\tsize_t rsize = sizeof(rbuf);
\tcapt_sendrecv(CAPT_GO_OFFLINE, jbuf, sizeof(jbuf), NULL, 0);
\tcapt_sendrecv(CAPT_RELEASE_UNIT, jbuf, sizeof(jbuf), rbuf, &rsize);
}

static uint16_t capt_reserve_unit(struct printer_state_s *state)
{
\tuint8_t buf[8];
\tsize_t size = sizeof(buf);

\tcapt_sendrecv(CAPT_RESERVE_UNIT, magicbuf_0, ARRAY_SIZE(magicbuf_0), buf, &size);

\tif (size >= 1 && (buf[0] & 0x80)) {
\t\tfprintf(stderr, "DEBUG: CAPT: ReserveUnit error flag 0x%02x — releasing stale job & retrying\\n",
\t\t\tbuf[0]);

\t\t/* Release stale reservation (0x8c) using reported or last persisted JobID */
\t\tuint16_t reply_id = (size >= 4) ? WORD(buf[2], buf[3]) : 0;
\t\tuint16_t saved_id = capt_load_last_jobid();
\t\tcapt_sendrecv(CAPT_DISCARD_DATA, NULL, 0, NULL, 0);
\t\tcapt_sendrecv(CAPT_CLEAR_MIS_PRINT, NULL, 0, NULL, 0);
\t\tcapt_sendrecv(CAPT_CLEAR_ERROR, NULL, 0, NULL, 0);
\t\tif (reply_id != 0)
\t\t\tcapt_try_release_id(reply_id);
\t\tif (saved_id != 0 && saved_id != reply_id)
\t\t\tcapt_try_release_id(saved_id);
\t\t/* Also try releasing JobID 0/1 if printer was reserved before persistence existed */
\t\tif (reply_id == 0 && saved_id == 0)
\t\t\tcapt_try_release_id(0);

\t\t/* Go offline first if not already offline (bounded to 15 polls = 1.5s) */
\t\tconst struct capt_status_s *status = lbp2900_get_status(state->ops);
\t\tif (!FLAG(status, CAPT_FL_OFFLINE)) {
\t\t\tcapt_sendrecv(CAPT_GO_OFFLINE, lbp3000_job_init, ARRAY_SIZE(lbp3000_job_init), NULL, 0);
\t\t\tfor (int i = 0; i < 15; i++) {
\t\t\t\tstatus = lbp2900_get_status(state->ops);
\t\t\t\tif (FLAG(status, CAPT_FL_OFFLINE))
\t\t\t\t\tbreak;
\t\t\t\tusleep(100000);
\t\t\t}
\t\t}
\t\tcapt_sendrecv(CAPT_DISCARD_DATA, NULL, 0, NULL, 0);
\t\tcapt_sendrecv(CAPT_CLEAR_MIS_PRINT, NULL, 0, NULL, 0);
\t\tcapt_sendrecv(CAPT_CLEAR_ERROR, NULL, 0, NULL, 0);
\t\tcapt_sendrecv(CAPT_GO_ONLINE, magicbuf_linux_online, ARRAY_SIZE(magicbuf_linux_online), NULL, 0);
\t\tlbp2900_wait_ready(state->ops);

\t\t/* Retry */
\t\tsize = sizeof(buf);
\t\tcapt_sendrecv(CAPT_RESERVE_UNIT, magicbuf_0, ARRAY_SIZE(magicbuf_0), buf, &size);
\t\tif (size >= 1 && (buf[0] & 0x80)) {
\t\t\tfprintf(stderr, "STATE: +other-error\\nERROR: CAPT: ReserveUnit failed (0x%02x) after error recovery — power-cycle printer or Reset USB\\n",
\t\t\t\tbuf[0]);
\t\t\texit(1);
\t\t}
\t}

\tuint16_t jid = (size >= 4) ? WORD(buf[2], buf[3]) : 0;
\tif (jid != 0)
\t\tcapt_save_last_jobid(jid);
\treturn jid;
}"""
    if old_res in s:
        s = s.replace(old_res, new_res, 1)
        print("Patched prn_lbp2900.c with ReserveUnit 0x8c ReleaseUnit recovery")
    p.write_text(s, "utf-8")
PYEOF
  autoreconf -fi
  CFLAGS="-O3 -pipe" ./configure --prefix=/usr
  make -j"$(nproc)"
  make ppd || true
  install -Dm755 src/rastertocapt /usr/lib/cups/filter/rastertocapt

  mkdir -p /usr/share/cups/model/captdriver /var/lib/airprint-linux
  rm -f /usr/share/cups/model/captdriver/*.ppd
  find . -type f -name '*.ppd' -exec cp -f {} /usr/share/cups/model/captdriver/ \;
  find src -type f -name '*.drv' -exec ppdc -d /usr/share/cups/model/captdriver {} \; 2>/dev/null || true
  echo "${CAPT_PATCH_REV}" > "${STAMP_FILE}"
  echo "Đã biên dịch & cài đặt ValdikSS captdriver (val, patch ${CAPT_PATCH_REV}) thành công!"
fi

# Patch CUPS USB backend if installed CUPS < 2.4.17 (fixes OpenPrinting/cups#1461 DRAIN_OUTPUT stall)
CUPS_VER="$(dpkg-query -W -f='${Version}' cups 2>/dev/null | cut -d- -f1 || true)"
if [[ -n "${CUPS_VER}" ]] && dpkg --compare-versions "${CUPS_VER}" lt "2.4.17" && [[ ! -f /usr/lib/cups/backend/usb.orig ]]; then
  echo "Phát hiện CUPS ${CUPS_VER} (< 2.4.17): đang biên dịch bản vá chống race condition CUPS USB backend (cups#1461)..."
  apt-get install -y curl pkg-config libusb-1.0-0-dev zlib1g-dev libgnutls28-dev patch || true
  TMP_USB="$(mktemp -d)"
  (
    cd "${TMP_USB}"
    if curl -fsSL "https://github.com/OpenPrinting/cups/archive/refs/tags/v${CUPS_VER}.tar.gz" | tar -xz && \
       cd "cups-${CUPS_VER}" && \
       curl -fsSL "https://github.com/OpenPrinting/cups/commit/ca92bf7fcf18e6e055c63ff701934b5d74b5d80d.patch" -o anti-race.patch && \
       (patch -p1 -i anti-race.patch || patch -p1 --fuzz=3 -i anti-race.patch) && \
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
