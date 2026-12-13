#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""USB Printer Gadget (/dev/g_printer0) -> CUPS queue bridge daemon.

Reads raw print jobs sent from a PC connected over the board's USB OTG port
and submits them into CUPS's default (or configured) printer queue so PC USB
printing and Wi-Fi/LAN AirPrint share the same physical printer cleanly.
"""
from __future__ import annotations

import os
import select
import signal
import subprocess
import sys
import tempfile
import time

DEV_PATH = os.environ.get("AIRPRINT_GADGET_DEV", "/dev/g_printer0")
TARGET_PRINTER = os.environ.get("AIRPRINT_GADGET_PRINTER", "").strip()
IDLE_FLUSH_SEC = float(os.environ.get("AIRPRINT_GADGET_IDLE_SEC", "2.0"))
MAX_JOB_BYTES = 128 * 1024 * 1024

running = True


def on_signal(_sig, _frame):
    global running
    running = False


def submit_job(path: str, size: int) -> None:
    cmd = ["lp", "-t", "USB-PC-Bridge"]
    if TARGET_PRINTER:
        cmd += ["-d", TARGET_PRINTER]
    # Use raw passthrough if the host PC already rendered PCL/PS/CAPT, else auto-detect
    if os.environ.get("AIRPRINT_GADGET_RAW", "0") == "1":
        cmd += ["-o", "raw"]
    cmd.append(path)
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    if p.returncode == 0:
        print(f"Submitted USB bridge job ({size} bytes): {p.stdout.decode('utf-8','replace').strip()}", flush=True)
    else:
        print(f"Failed USB bridge job ({size} bytes): {p.stderr.decode('utf-8','replace').strip()}", file=sys.stderr, flush=True)


def main() -> None:
    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)

    while running:
        if not os.path.exists(DEV_PATH):
            time.sleep(2.0)
            continue
        fd = -1
        tmp = None
        tmp_path = ""
        try:
            fd = os.open(DEV_PATH, os.O_RDONLY | os.O_NONBLOCK)
            print(f"USB Printer Gadget bridge watching {DEV_PATH}", flush=True)
            total = 0
            oversized = False
            last_rx = 0.0

            while running:
                rlist, _, _ = select.select([fd], [], [], 0.5)
                now = time.monotonic()
                if rlist:
                    try:
                        chunk = os.read(fd, 65536)
                    except BlockingIOError:
                        chunk = b""
                    if chunk:
                        if tmp is None:
                            tf = tempfile.NamedTemporaryFile(prefix="usb_bridge_", suffix=".prn", delete=False)
                            tmp = tf
                            tmp_path = tf.name
                            total = 0
                        if total + len(chunk) > MAX_JOB_BYTES:
                            oversized = True
                        if not oversized:
                            tmp.write(chunk)
                            total += len(chunk)
                        last_rx = now
                if tmp is not None and (now - last_rx) >= IDLE_FLUSH_SEC:
                    tmp.close()
                    tmp = None
                    try:
                        if oversized:
                            print(f"Discarded USB bridge job over {MAX_JOB_BYTES} bytes", file=sys.stderr, flush=True)
                        elif total > 0:
                            submit_job(tmp_path, total)
                    finally:
                        try:
                            os.unlink(tmp_path)
                        except OSError:
                            pass
                        tmp_path = ""
                        total = 0
                        oversized = False
        except OSError as exc:
            print(f"Gadget device error ({exc}); retrying...", file=sys.stderr, flush=True)
            time.sleep(2.0)
        finally:
            if tmp is not None:
                tmp.close()
            if tmp_path:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
            if fd >= 0:
                try:
                    os.close(fd)
                except OSError:
                    pass


if __name__ == "__main__":
    main()
