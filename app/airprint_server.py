#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""AirPrint Linux — Portable CUPS + Avahi AirPrint Web Console.

Zero external Python dependencies (standard library only). Works across any
Armbian, Raspberry Pi OS, Debian, or Ubuntu host (arm64, armhf, amd64).
"""
from __future__ import annotations

import ctypes
import glob
import hashlib
import hmac
import html as html_mod
import io
import json
import mimetypes
import os
import platform
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import xml.etree.ElementTree as ET
from email.parser import BytesParser
from email.policy import default as email_policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
SCRIPTS_DIR = APP_DIR.parent / "scripts"
VERSION_FILE = APP_DIR.parent / "VERSION"
VERSION = VERSION_FILE.read_text(encoding="utf-8").strip() if VERSION_FILE.exists() else "12/12/2026"
ENV_FILE = Path("/etc/default/airprint-linux")

HOST = os.environ.get("AIRPRINT_HOST", "0.0.0.0")
PORT = int(os.environ.get("AIRPRINT_PORT", "8088"))
RAW9100_BASE_PORT = int(os.environ.get("AIRPRINT_RAW9100_BASE", "9100"))
MAX_UPLOAD_BYTES = int(os.environ.get("AIRPRINT_MAX_UPLOAD_MB", "100")) * 1024 * 1024

_default_scans_dir = Path(os.environ.get("AIRPRINT_SCANS_DIR", "/var/lib/airprint-linux/scans"))
try:
    _default_scans_dir.mkdir(parents=True, exist_ok=True)
    SCANS_DIR = _default_scans_dir
except OSError:
    SCANS_DIR = Path(tempfile.gettempdir()) / "airprint-scans"
    SCANS_DIR.mkdir(parents=True, exist_ok=True)

RE_PRINTER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
RE_JOB_ID = re.compile(r"^[A-Za-z0-9._-]+-\d+$|^\d+$")
RE_RANGE = re.compile(r"^[0-9,\-\s]{1,64}$")
RE_SCAN_FILE = re.compile(r"^[A-Za-z0-9._-]+\.(jpg|jpeg|png|pdf)$")
ALLOWED_MEDIA = {
    "A4", "A5", "A6", "A3", "B5", "ISOB5", "B4", "B6", "ISOB6",
    "Letter", "Legal", "Folio", "Executive", "Statement", "8x10",
    "4x6", "5x7", "Postcard",
    "EnvDL", "EnvC5", "EnvC6", "C6", "Env10", "EnvMonarch",
    "w288h432", "Custom.100x150mm", "Custom.100x100mm",
    "Custom.75x100mm", "Custom.50x30mm", "Custom.80x200mm", "Custom.58x200mm",
}
ALLOWED_SIDES = {"one-sided", "two-sided-long-edge", "two-sided-short-edge"}
ALLOWED_NUP = {"1", "2", "4", "6", "9"}
ALLOWED_ORIENT = {"auto", "3", "4", "5", "6"}
ALLOWED_EXTS = {".pdf", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".txt", ".ps"}
ALLOWED_SCAN_DPI = {75, 100, 150, 200, 300, 600}
ALLOWED_SCAN_MODES = {"Color", "Gray", "Lineart"}
ALLOWED_SCAN_FORMATS = {"jpeg", "png", "pdf"}
SCAN_PAPER_MM = {
    "A4": (210.0, 297.0),
    "A5": (148.0, 210.0),
    "A6": (105.0, 148.0),
    "B5": (182.0, 257.0),
    "Letter": (215.9, 279.4),
    "Legal": (215.9, 355.6),
    "Max": None,
}

SCAN_LOCK = threading.Lock()
SCAN_BUSY = False
_SCANNER_CACHE: dict = {"ts": 0.0, "devices": []}
_ESCL_JOBS: dict[str, dict] = {}
_ESCL_LOCK = threading.Lock()
_ESCL_UUID = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"airprint-linux-escl-{socket.gethostname()}"))
_UPDATE_LOCK = threading.Lock()
_UPDATE_STATE: dict = {
    "current": VERSION,
    "latest": "",
    "update_available": False,
    "notes": "",
    "source_url": "https://raw.githubusercontent.com/marion001/AirPrint-Linux-Server/main/version.json",
    "checked_at": "",
    "busy": False,
    "error": "",
}


def read_env_flag(key: str, default: str = "1") -> str:
    if ENV_FILE.is_file():
        for line in ENV_FILE.read_text("utf-8", errors="ignore").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            if k.strip() == key:
                return v.strip().strip('"').strip("'")
    return os.environ.get(key, default).strip()


def write_env_flag(key: str, value: str) -> bool:
    try:
        lines = ENV_FILE.read_text("utf-8", errors="ignore").splitlines() if ENV_FILE.is_file() else []
        updated = False
        new_lines = []
        for line in lines:
            if line.strip().startswith(f"{key}="):
                new_lines.append(f"{key}={value}")
                updated = True
            else:
                new_lines.append(line)
        if not updated:
            new_lines.append(f"{key}={value}")
        ENV_FILE.parent.mkdir(parents=True, exist_ok=True)
        ENV_FILE.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        return True
    except OSError:
        return False


def run_cmd(args: list[str], timeout: int = 15, input_bytes: bytes | None = None) -> tuple[int, str, str]:
    if args and args[0] == "lp":
        mark_print_activity()
    try:
        p = subprocess.run(
            args,
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
            env={**os.environ, "LC_ALL": "C"} if args[0] == "lpstat" else None,
        )
        return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
    except FileNotFoundError:
        return 127, "", f"Command not found: {args[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", f"Command timed out: {' '.join(args[:2])}"
    except Exception as exc:
        return 1, "", str(exc)


def get_primary_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("1.1.1.1", 80))
            return s.getsockname()[0]
    except Exception:
        pass
    rc, out, _ = run_cmd(["hostname", "-I"], timeout=3)
    if rc == 0:
        for tok in out.split():
            if "." in tok and not tok.startswith("127."):
                return tok
    return "127.0.0.1"


def read_text(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace").strip()
    except Exception:
        return ""


def get_service_state(name: str) -> str:
    rc, out, _ = run_cmd(["systemctl", "is-active", name], timeout=4)
    st = out.strip()
    if st in ("active", "inactive", "activating", "failed"):
        return st
    if name == "cups":
        rc2, _, _ = run_cmd(["lpstat", "-r"], timeout=3)
        return "active" if rc2 == 0 else "inactive"
    return "unknown"


def get_system_info() -> dict:
    board = ""
    armbian_rel = read_text("/etc/armbian-release")
    for line in armbian_rel.splitlines():
        if line.startswith("BOARD_NAME="):
            board = line.split("=", 1)[1].strip().strip('"')
            break
    os_name = platform.platform()
    for line in read_text("/etc/os-release").splitlines():
        if line.startswith("PRETTY_NAME="):
            os_name = line.split("=", 1)[1].strip().strip('"')
            break

    temp_c = None
    for tz in sorted(glob.glob("/sys/class/thermal/thermal_zone*/temp")):
        raw = read_text(tz)
        if raw.isdigit():
            val = int(raw)
            temp_c = round(val / 1000.0 if val > 200 else float(val), 1)
            break

    mem_total = mem_avail = 0
    for line in read_text("/proc/meminfo").splitlines():
        if line.startswith("MemTotal:"):
            mem_total = int(line.split()[1]) // 1024
        elif line.startswith("MemAvailable:"):
            mem_avail = int(line.split()[1]) // 1024

    uptime_s = 0
    up = read_text("/proc/uptime").split()
    if up:
        try:
            uptime_s = int(float(up[0]))
        except ValueError:
            pass

    disk = shutil.disk_usage("/")
    udcs = [Path(p).name for p in sorted(glob.glob("/sys/class/udc/*"))]
    gadget_dev = Path("/dev/g_printer0").exists()

    rc_usb, usb_out, _ = run_cmd(["lsusb"], timeout=5)
    usb_devices = []
    if rc_usb == 0:
        for line in usb_out.splitlines():
            line = line.strip()
            if not line or "root hub" in line.lower():
                continue
            usb_devices.append(line)

    return {
        "version": VERSION,
        "hostname": socket.gethostname(),
        "ip": get_primary_ip(),
        "port": PORT,
        "arch": platform.machine(),
        "kernel": platform.release(),
        "board": board or platform.machine(),
        "os": os_name,
        "cpus": os.cpu_count() or 1,
        "temp_c": temp_c,
        "mem_total_mb": mem_total,
        "mem_used_mb": max(0, mem_total - mem_avail),
        "disk_total_gb": round(disk.total / (1024 ** 3), 1),
        "disk_free_gb": round(disk.free / (1024 ** 3), 1),
        "uptime_s": uptime_s,
        "services": {
            "cups": get_service_state("cups"),
            "avahi": get_service_state("avahi-daemon"),
            "usb_gadget": get_service_state("airprint-usb-gadget"),
        },
        "udc": udcs,
        "gadget_ready": gadget_dev,
        "gadget_raw": read_env_flag("AIRPRINT_GADGET_RAW", "0") in ("1", "true", "yes", "on"),
        "usb_devices": usb_devices,
        "auto_add": read_env_flag("AIRPRINT_AUTO_ADD", "1") not in ("0", "false", "no", "off"),
        "raw9100": is_raw9100_enabled(),
        "raw9100_ports": RAW9100.get_map(),
        "auto_update": read_env_flag("AIRPRINT_AUTO_UPDATE", "1") not in ("0", "false", "no", "off"),
        "cups_debug": "LogLevel debug" in read_text("/etc/cups/cupsd.conf"),
        "update_available": bool(_UPDATE_STATE.get("update_available")),
        "latest_version": _UPDATE_STATE.get("latest") or "",
        "sane_installed": shutil.which("scanimage") is not None,
        "scan_busy": SCAN_BUSY,
        "escl_url": f"http://{get_primary_ip()}:{PORT}/eSCL",
    }


CAPT_USB_PIDS = {
    0x2676: "LBP2900",
    0x266A: "LBP3000",
    0x267E: "LBP3000",
    0x26DA: "LBP3010",
    0x26DB: "LBP3018/3050",
    0x26B9: "LBP3100",
    0x271A: "LBP6000",
    0x2771: "LBP6020",
}
_CAPT_PROBE_LOCK = threading.Lock()
_CAPT_PROBE_CACHE: dict[str, tuple[float, dict | None]] = {}
_LAST_JOB_ACTIVITY_TS: float = 0.0
_LIBUSB_HANDLE: ctypes.CDLL | None = None
_LIBUSB_INIT_DONE = False


def mark_print_activity() -> None:
    global _LAST_JOB_ACTIVITY_TS
    _LAST_JOB_ACTIVITY_TS = time.time()


def _get_libusb() -> ctypes.CDLL | None:
    global _LIBUSB_HANDLE, _LIBUSB_INIT_DONE
    if _LIBUSB_INIT_DONE:
        return _LIBUSB_HANDLE
    _LIBUSB_INIT_DONE = True
    for name in ("libusb-1.0.so.0", "libusb-1.0.so"):
        try:
            lib = ctypes.CDLL(name)
            lib.libusb_init.argtypes = [ctypes.POINTER(ctypes.c_void_p)]
            lib.libusb_init.restype = ctypes.c_int
            lib.libusb_exit.argtypes = [ctypes.c_void_p]
            lib.libusb_exit.restype = None
            lib.libusb_open_device_with_vid_pid.argtypes = [ctypes.c_void_p, ctypes.c_uint16, ctypes.c_uint16]
            lib.libusb_open_device_with_vid_pid.restype = ctypes.c_void_p
            lib.libusb_kernel_driver_active.argtypes = [ctypes.c_void_p, ctypes.c_int]
            lib.libusb_kernel_driver_active.restype = ctypes.c_int
            lib.libusb_detach_kernel_driver.argtypes = [ctypes.c_void_p, ctypes.c_int]
            lib.libusb_detach_kernel_driver.restype = ctypes.c_int
            lib.libusb_claim_interface.argtypes = [ctypes.c_void_p, ctypes.c_int]
            lib.libusb_claim_interface.restype = ctypes.c_int
            lib.libusb_release_interface.argtypes = [ctypes.c_void_p, ctypes.c_int]
            lib.libusb_release_interface.restype = ctypes.c_int
            lib.libusb_close.argtypes = [ctypes.c_void_p]
            lib.libusb_close.restype = None
            lib.libusb_bulk_transfer.argtypes = [
                ctypes.c_void_p,
                ctypes.c_ubyte,
                ctypes.c_void_p,
                ctypes.c_int,
                ctypes.POINTER(ctypes.c_int),
                ctypes.c_uint,
            ]
            lib.libusb_bulk_transfer.restype = ctypes.c_int
            _LIBUSB_HANDLE = lib
            return lib
        except OSError:
            continue
    return None


def decode_capt_hardware_status(payload: bytes) -> dict | None:
    bas, cnt, pap = payload[0], payload[9], payload[10]
    eng = int.from_bytes(payload[12:14], "little")
    raw = f"Bas=0x{bas:02X} Pap=0x{pap:02X} Cnt=0x{cnt:02X} Eng=0x{eng:04X}"
    for mask, code in ((0x0100, "paper_jam"), (0x4000, "cover_open"),
                       (0x2000, "no_cartridge"), (0x0002, "service_error")):
        if eng & mask:
            return {"code": code, "level": "err", "raw": raw}
    if pap == 0 or cnt & 0x40:
        return {"code": "out_of_paper", "level": "err", "raw": raw}
    # This reply reports FREE and OFFLINE together, with paper and no engine error.
    if bas == 0x31 and pap == 0x80 and cnt == 0 and eng == 0:
        return {"code": "capt_idle_offline", "level": "info", "raw": raw}
    if bas & 0x12:
        return {"code": "offline", "level": "warn", "raw": raw}
    return None


def probe_capt_hardware_status(uri: str) -> dict | None:
    """Read-only Canon CAPT GetExtendedStatus probe via libusb when printer is idle.

    Detects live hardware faults (paper jam, cover open, no cartridge, out of paper,
    offline, disconnected) without feeding paper or interfering with active CUPS jobs.
    """
    low = (uri or "").lower()
    if not low.startswith("usb://canon/lbp"):
        return None
    if read_env_flag("AIRPRINT_CAPT_PROBE", "1") in ("0", "false", "no", "off"):
        return None
    now = time.time()
    # Never touch USB via libusb while a print job is active or within 25s of recent printing
    # (prevents interface contention and Canon CAPT ReserveUnit 0x8c desync between consecutive jobs).
    if (now - _LAST_JOB_ACTIVITY_TS) < 25.0:
        return None
    with _CAPT_PROBE_LOCK:
        cached = _CAPT_PROBE_CACHE.get(uri)
        if cached and (now - cached[0]) < 30.0:
            return cached[1]

        lib = _get_libusb()
        if not lib:
            return None

        # Determine candidate PIDs matching the URI model if possible
        pids = list(CAPT_USB_PIDS.keys())
        for pid, model in CAPT_USB_PIDS.items():
            if model.split("/")[0].lower() in low:
                pids = [pid] + [p for p in pids if p != pid]
                break

        result: dict | None = None
        ctx = ctypes.c_void_p()
        if lib.libusb_init(ctypes.byref(ctx)) != 0:
            return None
        try:
            dev = None
            for pid in pids:
                d = lib.libusb_open_device_with_vid_pid(ctx, 0x04A9, pid)
                if d:
                    dev = d
                    break
            if not dev:
                result = {"code": "disconnected", "level": "warn", "raw": "USB device offline"}
            else:
                claimed = False
                try:
                    # Detach usblp if active (keep detached like CUPS no-reattach quirk)
                    if lib.libusb_kernel_driver_active(dev, 0) == 1:
                        lib.libusb_detach_kernel_driver(dev, 0)
                    if lib.libusb_claim_interface(dev, 0) != 0:
                        # Busy (active print job or another process owns interface 0) -> do not disturb
                        result = None
                    else:
                        claimed = True
                        # Drain any leftover unread reply bytes silently
                        tmp = (ctypes.c_ubyte * 256)()
                        rx = ctypes.c_int(0)
                        lib.libusb_bulk_transfer(dev, 0x82, tmp, 256, ctypes.byref(rx), 30)

                        # Send 4-byte read-only GetExtendedStatus (A8 A0 04 00)
                        cmd = (ctypes.c_ubyte * 4)(0xA8, 0xA0, 0x04, 0x00)
                        tx = ctypes.c_int(0)
                        rc_w = lib.libusb_bulk_transfer(dev, 0x01, cmd, 4, ctypes.byref(tx), 250)
                        resp = bytearray()
                        if rc_w == 0 and tx.value == 4:
                            for _ in range(4):
                                buf = (ctypes.c_ubyte * 256)()
                                r = ctypes.c_int(0)
                                rc_r = lib.libusb_bulk_transfer(dev, 0x82, buf, 256, ctypes.byref(r), 200)
                                if rc_r == 0 and r.value > 0:
                                    resp.extend(bytes(buf[: r.value]))
                                    if len(resp) >= 4:
                                        expected = resp[2] | (resp[3] << 8)
                                        if len(resp) >= expected:
                                            break
                                else:
                                    break

                        if len(resp) >= 24 and resp[0] == 0xA8 and resp[1] == 0xA0:
                            result = decode_capt_hardware_status(resp[4:])
                finally:
                    if claimed:
                        lib.libusb_release_interface(dev, 0)
                    lib.libusb_close(dev)
        except Exception:
            result = None
        finally:
            lib.libusb_exit(ctx)

        _CAPT_PROBE_CACHE[uri] = (now, result)
        return result


def _scan_sysfs_usb_devices() -> list[dict] | None:
    """Read attached USB devices directly from Linux /sys/bus/usb/devices (<1 ms, zero subprocesses)."""
    root = Path("/sys/bus/usb/devices")
    if not root.is_dir():
        return None
    devices: list[dict] = []
    try:
        for entry in root.iterdir():
            vid_file = entry / "idVendor"
            if not vid_file.is_file():
                continue
            def _rd(name: str) -> str:
                f = entry / name
                try:
                    return f.read_text("utf-8", errors="ignore").strip() if f.is_file() else ""
                except OSError:
                    return ""
            is_printer = False
            try:
                for sub in entry.iterdir():
                    cls_f = sub / "bInterfaceClass"
                    if cls_f.is_file():
                        cls_val = cls_f.read_text("utf-8", errors="ignore").strip().lower()
                        if cls_val == "07":
                            is_printer = True
                            break
            except OSError:
                pass
            devices.append({
                "vid": _rd("idVendor").lower(),
                "pid": _rd("idProduct").lower(),
                "serial": _rd("serial").lower(),
                "manufacturer": _rd("manufacturer").lower(),
                "product": _rd("product").lower(),
                "is_printer": is_printer,
            })
    except OSError:
        return None
    return devices


def check_usb_printer_connected(uri: str, usb_devs: list[dict] | None) -> bool | None:
    """Verify whether a CUPS usb:// or hp:/usb/ printer is physically powered on & plugged in."""
    if not uri or usb_devs is None:
        return None
    low = uri.lower()
    if not (low.startswith("usb://") or low.startswith("hp:/usb/")):
        return None
    parsed = urlparse(uri)
    qs = parse_qs(parsed.query)
    serial = (qs.get("serial") or [""])[0].strip().lower()
    if serial:
        return any(d["serial"] == serial for d in usb_devs if d["serial"])

    # No serial in URI: match make/model tokens against sysfs manufacturer + product
    if low.startswith("usb://"):
        make = unquote(parsed.netloc or "").strip().lower()
        model = unquote((parsed.path or "").lstrip("/")).strip().lower()
    else:
        make = "hp"
        model = unquote((parsed.path or "").replace("/usb/", "", 1)).replace("_", " ").strip().lower()

    if make in ("", "unknown") and model in ("", "printer", "usb printer"):
        return any(d["is_printer"] for d in usb_devs)

    model_tokens = [tok for tok in re.split(r"[^a-z0-9]+", model) if len(tok) >= 3 and tok not in ("series", "printer", "usb", "device", "class")]
    for d in usb_devs:
        hay = f"{d['manufacturer']} {d['product']}"
        if model_tokens and any(tok in hay for tok in model_tokens):
            return True
        if d["is_printer"] and make and make in hay:
            return True
    return False


def classify_printer_alert(p: dict, usb_devs: list[dict] | None = None) -> dict | None:
    """Derive a structured hardware/CUPS alert from USB presence, CUPS Alerts, reason text, or live CAPT probe."""
    uri = p.get("uri", "")
    # 1. Universal USB power/cable check for ALL brands (HP, Brother, Epson, Canon, Samsung, Thermal...)
    if p.get("state") != "processing":
        usb_ok = check_usb_printer_connected(uri, usb_devs)
        if usb_ok is False:
            with _CAPT_PROBE_LOCK:
                _CAPT_PROBE_CACHE.pop(uri, None)
            return {"code": "disconnected", "level": "warn", "raw": "USB offline"}

    alerts_str = " ".join(p.get("alerts") or []).lower()
    reason_str = (p.get("reason") or "").lower()
    combined = f"{alerts_str} {reason_str}".strip()

    if any(k in combined for k in ("media-jam", "paper jam", "paper-jam", "jammed")):
        return {"code": "paper_jam", "level": "err", "raw": p.get("reason") or alerts_str}
    if any(k in combined for k in ("cover-open", "door-open", "door open", "cover open", "interlock-open")):
        return {"code": "cover_open", "level": "err", "raw": p.get("reason") or alerts_str}
    if any(k in combined for k in ("no cartridge", "toner-empty", "marker-supply-empty", "cartridge")):
        return {"code": "no_cartridge", "level": "err", "raw": p.get("reason") or alerts_str}
    if any(k in combined for k in ("media-empty", "media-needed", "out of paper", "out-of-paper", "no paper")):
        return {"code": "out_of_paper", "level": "err", "raw": p.get("reason") or alerts_str}
    if any(k in combined for k in ("toner-low", "marker-supply-low", "ink-low")):
        return {"code": "toner_low", "level": "warn", "raw": p.get("reason") or alerts_str}
    if any(k in combined for k in ("offline-report", "unplugged", "not connected", "waiting for printer to become available")):
        return {"code": "disconnected", "level": "warn", "raw": p.get("reason") or alerts_str}
    if any(k in combined for k in ("capt: bad reply", "capt: no reply", "capt: unable", "filter failed", "printer fault", "service_call", "error")):
        if "no profiles specified" not in combined and "rendering completed" not in combined:
            return {"code": "job_error", "level": "err", "raw": p.get("reason") or alerts_str}

    # 2. Live read-only hardware probe for idle Canon CAPT USB printers
    if p.get("state") == "idle":
        hw = probe_capt_hardware_status(uri)
        if hw:
            return hw
    return None


def list_printers() -> list[dict]:
    rc_def, out_def, _ = run_cmd(["lpstat", "-d"], timeout=5)
    default_name = ""
    if rc_def == 0 and ":" in out_def:
        default_name = out_def.split(":", 1)[1].strip()

    rc_v, out_v, _ = run_cmd(["lpstat", "-v"], timeout=5)
    uris: dict[str, str] = {}
    if rc_v == 0:
        for line in out_v.splitlines():
            m = re.match(r"^device for\s+(\S+):\s+(.+)$", line.strip())
            if m:
                uris[m.group(1)] = m.group(2).strip()

    rc_p, out_p, _ = run_cmd(["lpstat", "-l", "-p"], timeout=6)
    printers: list[dict] = []
    cur: dict | None = None
    if rc_p == 0:
        for raw in out_p.splitlines():
            line = raw.rstrip()
            m = re.match(r"^printer\s+(\S+)\s+(.+)$", line)
            if m:
                if cur:
                    printers.append(cur)
                name, rest = m.group(1), m.group(2)
                low = rest.lower()
                if "disabled" in low:
                    state = "stopped"
                elif "now printing" in low:
                    state = "processing"
                else:
                    state = "idle"
                cur = {
                    "name": name,
                    "state": state,
                    "status_line": rest,
                    "default": name == default_name,
                    "uri": uris.get(name, ""),
                    "description": "",
                    "location": "",
                    "reason": "",
                    "alerts": [],
                    "shared": True,
                }
            elif cur and raw.startswith("\t"):
                kv = raw.strip()
                if kv.startswith("Description:"):
                    cur["description"] = kv.split(":", 1)[1].strip()
                elif kv.startswith("Location:"):
                    cur["location"] = kv.split(":", 1)[1].strip()
                elif kv.startswith("Alerts:"):
                    val = kv.split(":", 1)[1].strip()
                    if val and val != "none":
                        cur["alerts"] = [tok for tok in val.split() if tok and tok != "none"]
                        if not cur["reason"]:
                            cur["reason"] = val
                elif not cur["reason"] and kv and not any(
                    kv.startswith(prefix)
                    for prefix in (
                        "Form mounted:", "Content types:", "Printer types:",
                        "Connection:", "Interface:", "On fault:", "After fault:",
                        "Users allowed:", "Forms allowed:", "Banner required",
                        "Charset sets:", "Default pitch:", "Default page size:",
                        "Default port settings:", "(all)", "(none)",
                    )
                ):
                    cur["reason"] = kv
        if cur:
            printers.append(cur)

    # Fallback if lpstat -p returned empty but -v had entries
    known = {p["name"] for p in printers}
    for name, uri in uris.items():
        if name not in known:
            printers.append({
                "name": name,
                "state": "unknown",
                "status_line": "",
                "default": name == default_name,
                "uri": uri,
                "description": name,
                "location": "",
                "reason": "",
                "shared": True,
            })

    rc_a, out_a, _ = run_cmd(["lpstat", "-a"], timeout=5)
    accepting = {}
    if rc_a == 0:
        for line in out_a.splitlines():
            name, _, status = line.partition(" ")
            if status.startswith(("accepting requests", "not accepting requests")):
                accepting[name] = status.startswith("accepting requests")

    # Attach live IPP URL, RAW TCP 9100+ port, and hardware/USB/CUPS alert classification
    ip = get_primary_ip()
    usb_devs = _scan_sysfs_usb_devices()
    # Only reconcile reservations when CUPS confirms its complete queue list.
    raw_ports = (RAW9100.sync(printers, prune_missing=True)
                 if rc_v == 0 else RAW9100.get_map())
    for p in printers:
        p["ipp_url"] = f"http://{ip}:631/printers/{p['name']}"
        rport = raw_ports.get(p["name"])
        p["raw9100_port"] = rport
        p["raw9100_addr"] = f"{ip}:{rport}" if rport else ""
        uri = p["uri"]
        usb = uri.lower().startswith(("usb://", "hp:/usb/"))
        connected = check_usb_printer_connected(uri, usb_devs) if usb else None
        p["usb_status"] = ({True: "connected", False: "disconnected", None: "unknown"}[connected]
                           if usb else "not_usb" if uri else "unknown")
        p["accepting"] = accepting.get(p["name"])
        p["alert"] = classify_printer_alert(p, usb_devs)
    return printers


# ---------------------------------------------------------------------------
# Multi-Printer RAW TCP 9100+ (JetDirect / AppSocket) -> CUPS Spooler Bridge
# ---------------------------------------------------------------------------
AVAHI_RAW9100_SERVICE = Path("/etc/avahi/services/airprint-raw9100.service")
RAW9100_PORTS_FILE = Path(os.environ.get("AIRPRINT_RAW9100_PORTS_FILE", "/var/lib/airprint-linux/raw9100_ports.json"))


def is_raw9100_enabled() -> bool:
    return read_env_flag("AIRPRINT_RAW9100", "1") not in ("0", "false", "no", "off")


class Raw9100Manager:
    """Listens on TCP 9100, 9101, ... (one pinned port per CUPS printer)
    and spools incoming jobs cleanly through CUPS (zero USB lock conflict)."""

    MAX_PORTS = 16
    CHUNK_SIZE = 65536
    IDLE_TIMEOUT_S = 30.0

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._servers: dict[int, socket.socket] = {}
        self._port_target: dict[int, str] = {}
        self._printer_port: dict[str, int] = {}
        self._pinned: dict[str, int] = self._load_pinned()
        self._avahi_sig = ""

    def _load_pinned(self) -> dict[str, int]:
        try:
            if not RAW9100_PORTS_FILE.is_file():
                return {}
            data = json.loads(RAW9100_PORTS_FILE.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return {}
            out: dict[str, int] = {}
            used_ports: set[int] = set()
            lo, hi = RAW9100_BASE_PORT, RAW9100_BASE_PORT + self.MAX_PORTS - 1
            for k, v in data.items():
                if isinstance(k, str) and RE_PRINTER.match(k) and isinstance(v, int) and lo <= v <= hi and v not in used_ports:
                    out[k] = v
                    used_ports.add(v)
            return out
        except Exception:
            return {}

    def _save_pinned_locked(self) -> None:
        try:
            RAW9100_PORTS_FILE.parent.mkdir(parents=True, exist_ok=True)
            tmp = RAW9100_PORTS_FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._pinned, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            tmp.replace(RAW9100_PORTS_FILE)
        except OSError:
            pass

    def rename_printer(self, old_name: str, new_name: str) -> None:
        if not old_name or not new_name or old_name == new_name:
            return
        with self._lock:
            port = self._pinned.pop(old_name, None)
            if port is not None:
                self._pinned[new_name] = port
                if self._port_target.get(port) == old_name:
                    self._port_target[port] = new_name
                self._save_pinned_locked()

    def forget_printer(self, name: str) -> None:
        if not name:
            return
        with self._lock:
            if name in self._pinned:
                self._pinned.pop(name, None)
                self._save_pinned_locked()

    def get_map(self) -> dict[str, int]:
        with self._lock:
            return dict(self._printer_port)

    def stop_all(self) -> None:
        with self._lock:
            sockets = list(self._servers.values())
            self._servers.clear()
            self._port_target.clear()
            self._printer_port.clear()
        for s in sockets:
            try:
                s.close()
            except OSError:
                pass

    def _update_avahi(self, mapping: list[tuple[int, str, str]]) -> None:
        sig = json.dumps(mapping, sort_keys=True)
        if sig == self._avahi_sig:
            return
        self._avahi_sig = sig
        if not AVAHI_RAW9100_SERVICE.parent.is_dir():
            return
        try:
            if not mapping:
                if AVAHI_RAW9100_SERVICE.exists():
                    AVAHI_RAW9100_SERVICE.unlink()
                return
            lines = [
                '<?xml version="1.0" standalone="no"?>',
                '<!DOCTYPE service-group SYSTEM "avahi-service.dtd">',
                "<service-group>",
                '  <name replace-wildcards="yes">AirPrint RAW9100 on %h</name>',
            ]
            for port, pname, desc in mapping:
                ty = html_mod.escape(desc or pname)
                note = html_mod.escape(f"CUPS RAW TCP :{port} ({pname})")
                lines.extend([
                    "  <service>",
                    "    <type>_pdl-datastream._tcp</type>",
                    f"    <port>{port}</port>",
                    "    <txt-record>txtvers=1</txt-record>",
                    "    <txt-record>qtotal=1</txt-record>",
                    f"    <txt-record>ty={ty}</txt-record>",
                    f"    <txt-record>note={note}</txt-record>",
                    "    <txt-record>pdl=application/octet-stream,application/pdf,application/postscript</txt-record>",
                    "    <txt-record>Transparent=T</txt-record>",
                    "    <txt-record>Binary=T</txt-record>",
                    "    <txt-record>TBCP=F</txt-record>",
                    "  </service>",
                ])
            lines.append("</service-group>\n")
            AVAHI_RAW9100_SERVICE.write_text("\n".join(lines), encoding="utf-8")
        except OSError:
            pass

    def sync(self, printers: list[dict], *, prune_missing: bool = False) -> dict[str, int]:
        if prune_missing:
            names = {p["name"] for p in printers}
            with self._lock:
                retained = {name: port for name, port in self._pinned.items() if name in names}
                if retained != self._pinned:
                    self._pinned = retained
                    self._save_pinned_locked()
        if not is_raw9100_enabled():
            self.stop_all()
            self._update_avahi([])
            return {}

        # Preserve pinned ports for known printers so ports never jump on Windows/POS;
        # assign lowest free port (default printer first -> 9100) for newly added printers.
        ordered = sorted(printers, key=lambda x: (0 if x.get("default") else 1, str(x.get("name") or "").lower()))
        desired: dict[int, tuple[str, str]] = {}
        to_close: list[socket.socket] = []
        avahi_entries: list[tuple[int, str, str]] = []
        with self._lock:
            pinned_changed = False
            lo, hi = RAW9100_BASE_PORT, RAW9100_BASE_PORT + self.MAX_PORTS - 1
            taken: set[int] = set(self._pinned.values())
            for p in ordered:
                name = str(p.get("name") or "")
                if not name or not RE_PRINTER.match(name):
                    continue
                port = self._pinned.get(name)
                if port is None or port < lo or port > hi:
                    free_port = next((cand for cand in range(lo, hi + 1) if cand not in taken), None)
                    if free_port is None:
                        continue
                    port = free_port
                    self._pinned[name] = port
                    taken.add(port)
                    pinned_changed = True
                if port not in desired:
                    desired[port] = (name, str(p.get("description") or name))
            if pinned_changed:
                self._save_pinned_locked()

            for port in list(self._servers.keys()):
                if port not in desired:
                    to_close.append(self._servers.pop(port))
                    self._port_target.pop(port, None)

            new_printer_port: dict[str, int] = {}
            for port, (pname, desc) in desired.items():
                self._port_target[port] = pname
                if port not in self._servers:
                    sock = self._open_listener(port)
                    if sock is not None:
                        self._servers[port] = sock
                        threading.Thread(
                            target=self._accept_loop,
                            args=(sock, port),
                            name=f"raw9100-{port}",
                            daemon=True,
                        ).start()
                if port in self._servers:
                    new_printer_port[pname] = port
                    avahi_entries.append((port, pname, desc))
            self._printer_port = new_printer_port
            result = dict(new_printer_port)

        for s in to_close:
            try:
                s.close()
            except OSError:
                pass
        self._update_avahi(avahi_entries)
        return result

    def _open_listener(self, port: int) -> socket.socket | None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((HOST, port))
            sock.listen(8)
            sock.settimeout(1.0)
            print(f"RAW TCP 9100 bridge listening on {HOST}:{port}", flush=True)
            return sock
        except OSError as exc:
            print(f"RAW TCP :{port} bind failed: {exc}", flush=True)
            try:
                sock.close()
            except OSError:
                pass
            return None

    def _accept_loop(self, sock: socket.socket, port: int) -> None:
        while True:
            try:
                conn, addr = sock.accept()
            except socket.timeout:
                with self._lock:
                    if self._servers.get(port) is not sock:
                        break
                continue
            except OSError:
                break
            with self._lock:
                printer = self._port_target.get(port) if self._servers.get(port) is sock else None
            if not printer:
                conn.close()
                continue
            threading.Thread(
                target=self._handle_client,
                args=(conn, addr, port, printer),
                name=f"raw9100-job-{port}",
                daemon=True,
            ).start()

    def _handle_client(self, conn: socket.socket, addr: tuple, port: int, printer: str) -> None:
        peer_ip = addr[0] if addr else "unknown"
        max_bytes = max(MAX_UPLOAD_BYTES, 256 * 1024 * 1024)
        total = 0
        try:
            with conn, tempfile.TemporaryFile() as spool:
                conn.settimeout(self.IDLE_TIMEOUT_S)
                while True:
                    try:
                        chunk = conn.recv(self.CHUNK_SIZE)
                    except socket.timeout:
                        break
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > max_bytes:
                        print(f"RAW TCP :{port}: discarded job over {max_bytes} bytes from {peer_ip}", flush=True)
                        return
                    spool.write(chunk)
                if not total:
                    return

                spool.seek(0)
                is_pdf = spool.read(1024).lstrip().startswith(b"%PDF-")
                spool.seek(0)
                mode = "pdf" if is_pdf else "raw"
                cmd = ["lp", "-d", printer, "-t", f"RAW-{port} ({peer_ip})"]
                if not is_pdf:
                    cmd.extend(["-o", "raw"])
                proc = subprocess.run(cmd, stdin=spool, capture_output=True, timeout=30)
                status = (proc.stderr or proc.stdout).decode("utf-8", "replace").strip()
                print(
                    f"RAW TCP :{port} -> {printer} ({peer_ip}, {total} B, {mode}, rc={proc.returncode}) {status}",
                    flush=True,
                )
                trigger_state_refresh()
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"RAW TCP :{port} -> {printer} error ({peer_ip}, {total} B): {exc}", flush=True)


RAW9100 = Raw9100Manager()


_DOC_FMT_LABELS = {
    "application/pdf": "PDF",
    "application/vnd.cups-pdf": "PDF",
    "application/vnd.cups-pdf-banner": "Test Page",
    "application/postscript": "PostScript",
    "image/jpeg": "JPEG",
    "image/png": "PNG",
    "image/urf": "AirPrint URF",
    "image/pwg-raster": "PWG Raster",
    "text/plain": "Text",
    "application/octet-stream": "RAW",
}


def read_cups_job_meta(job_id: str) -> dict:
    """Read job information from the CUPS spool control file."""
    if "-" not in job_id:
        return {}
    num_s = job_id.rsplit("-", 1)[1]
    if not num_s.isdigit():
        return {}
    path = f"/var/spool/cups/c{int(num_s):05d}"
    try:
        b = Path(path).read_bytes()
    except OSError:
        return {}

    def get_str(attr: bytes) -> str:
        needle = len(attr).to_bytes(2, "big") + attr
        idx = b.find(needle)
        if idx == -1:
            return ""
        pos = idx + len(needle)
        if pos + 2 > len(b):
            return ""
        vlen = int.from_bytes(b[pos : pos + 2], "big")
        if pos + 2 + vlen > len(b):
            return ""
        return b[pos + 2 : pos + 2 + vlen].decode("utf-8", "replace").strip()

    title = get_str(b"job-name")
    mime = get_str(b"document-format") or get_str(b"document-format-supplied")
    fmt = _DOC_FMT_LABELS.get(mime.lower(), mime.split("/")[-1].upper() if "/" in mime else mime)

    # IPP job-state enum (tag 0x23): 7=canceled, 8=aborted, 9=completed
    cups_state = ""
    needle_st = b"\x00\x09job-state"
    idx_st = b.find(needle_st)
    if idx_st != -1:
        pos = idx_st + len(needle_st)
        if pos + 6 <= len(b) and int.from_bytes(b[pos : pos + 2], "big") == 4:
            code = int.from_bytes(b[pos + 2 : pos + 6], "big")
            cups_state = {
                3: "pending", 4: "held", 5: "processing", 6: "stopped",
                7: "canceled", 8: "aborted", 9: "completed",
            }.get(code, "")
    reason = get_str(b"job-state-message") or get_str(b"job-state-reasons")
    if reason in ("none", "job-completed-successfully"):
        reason = ""
    completed_at = None
    attr = b"\x00\x11time-at-completed"
    offset = b.find(attr)
    if offset != -1:
        value = offset + len(attr)
        if b[value:value + 2] == b"\x00\x04":
            timestamp = int.from_bytes(b[value + 2:value + 6], "big")
            if value + 6 <= len(b) and timestamp >= 946684800:
                completed_at = timestamp
    return {"title": title, "format": fmt, "cups_state": cups_state,
            "reason": reason, "completed_at": completed_at}


def list_jobs() -> list[dict]:
    jobs: list[dict] = []
    for flag, st in (("-o", "active"), ("-W", "completed")):
        args = ["lpstat", "-W", "completed", "-o"] if flag == "-W" else ["lpstat", "-o"]
        rc, out, _ = run_cmd(args, timeout=5)
        if rc != 0:
            continue
        lines = [l.strip() for l in out.splitlines() if l.strip()]
        if st == "completed":
            lines = lines[:20]
        for line in lines:
            parts = line.split(None, 3)
            if len(parts) < 3:
                continue
            job_id = parts[0]
            printer = job_id.rsplit("-", 1)[0] if "-" in job_id else ""
            meta = read_cups_job_meta(job_id)
            effective_st = st if st == "active" else (meta.get("cups_state") or "completed")
            jobs.append({
                "id": job_id,
                "printer": printer,
                "title": meta.get("title", ""),
                "format": meta.get("format", ""),
                "cups_state": meta.get("cups_state", ""),
                "reason": meta.get("reason", ""),
                "completed_at": meta.get("completed_at"),
                "user": parts[1],
                "size": parts[2],
                "time": parts[3] if len(parts) > 3 else "",
                "state": effective_st,
            })
    return jobs


# ---------------------------------------------------------------------------
# Web UI Authentication, Session Cookies & CLI-Recoverable Storage
# ---------------------------------------------------------------------------
AUTH_FILE = Path(os.environ.get("AIRPRINT_AUTH_FILE", "/etc/airprint-linux/auth.json"))
AUTH_PBKDF2_ITERS = 120_000
AUTH_SESSION_TTL = 7 * 24 * 3600
AUTH_COOKIE_NAME = "airprint_sid"
_AUTH_LOCK = threading.Lock()
_AUTH_SESSIONS: dict[str, dict] = {}
_AUTH_FAILS: dict[str, list[float]] = {}


def _auth_hash_pw(password: str, salt_hex: str | None = None) -> str:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, AUTH_PBKDF2_ITERS)
    return f"pbkdf2_sha256${AUTH_PBKDF2_ITERS}${salt.hex()}${dk.hex()}"


def _auth_verify_pw(password: str, stored_hash: str) -> bool:
    try:
        scheme, iters_s, salt_hex, expected_hex = stored_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iters_s))
        return hmac.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False


def _auth_gen_recovery() -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "-".join("".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(3))


def _auth_load(*, migrate: bool = False) -> tuple[dict, float]:
    default = {
        "enabled": False,
        "username": "admin",
        "password_hash": "",
        "recovery_code": "",
        "updated_at": "",
    }
    try:
        with AUTH_FILE.open(encoding="utf-8") as source:
            data = json.load(source)
            mtime = os.fstat(source.fileno()).st_mtime
        if (not isinstance(data, dict) or type(data.get("enabled")) is not bool
                or any(not isinstance(data.get(key, ""), str) for key in
                       ("username", "password_hash", "recovery_code", "updated_at"))):
            raise ValueError("Invalid authentication settings")
    except FileNotFoundError:
        if not AUTH_FILE.is_symlink():
            return default, 0.0
        return {**default, "enabled": True, "config_error": True}, 0.0
    except (OSError, ValueError):
        return {**default, "enabled": True, "config_error": True}, 0.0

    had_plain_password = "password_plain" in data
    data.pop("password_plain", None)
    default.update({key: data[key] for key in default.keys() & data.keys()})
    if migrate and had_plain_password:
        mtime = _auth_save(default)
    return default, mtime


def _auth_save(data: dict) -> float:
    data.pop("password_plain", None)
    AUTH_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(AUTH_FILE.parent, 0o700)
    except OSError:
        pass
    data["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    fd, tmp = tempfile.mkstemp(prefix=".auth-", dir=AUTH_FILE.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
            f.flush()
            mtime = os.fstat(f.fileno()).st_mtime
        os.replace(tmp, AUTH_FILE)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return mtime


def _auth_rate_limited(ip: str) -> bool:
    now = time.time()
    with _AUTH_LOCK:
        hist = [t for t in _AUTH_FAILS.get(ip, []) if now - t < 300.0]
        _AUTH_FAILS[ip] = hist
        return len(hist) >= 8


def _auth_record_fail(ip: str) -> None:
    now = time.time()
    with _AUTH_LOCK:
        hist = [t for t in _AUTH_FAILS.get(ip, []) if now - t < 300.0]
        hist.append(now)
        _AUTH_FAILS[ip] = hist


def _auth_clear_fail(ip: str) -> None:
    with _AUTH_LOCK:
        _AUTH_FAILS.pop(ip, None)


def _auth_create_session(username: str, mtime: float) -> str:
    tok = secrets.token_urlsafe(32)
    with _AUTH_LOCK:
        now = time.time()
        for k in [k for k, v in _AUTH_SESSIONS.items() if v["exp"] < now]:
            _AUTH_SESSIONS.pop(k, None)
        _AUTH_SESSIONS[tok] = {"username": username, "exp": now + AUTH_SESSION_TTL, "mtime": mtime}
    return tok


def _auth_check_token(tok: str) -> bool:
    cfg, mtime = _auth_load()
    if cfg.get("config_error"):
        return False
    if not cfg.get("enabled"):
        return True
    if not tok:
        return False
    now = time.time()
    with _AUTH_LOCK:
        sess = _AUTH_SESSIONS.get(tok)
        if not sess:
            return False
        if sess["exp"] < now or sess["mtime"] != mtime:
            _AUTH_SESSIONS.pop(tok, None)
            return False
        return True


def _parse_cookie(header_val: str, name: str) -> str:
    for part in (header_val or "").split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            if k.strip() == name:
                return v.strip()
    return ""


# ---------------------------------------------------------------------------
# Background State Cache & SSE Hub (/events)
# ---------------------------------------------------------------------------
_STATE_COND = threading.Condition()
_STATE_TRIGGER = threading.Event()
_STATE_VERSION = 0
_STATE_JSON_BYTES = b""
_STATE_CORE_SIG = ""
_SSE_CLIENTS = 0  # guarded by _STATE_COND
_PRINTER_DIAGNOSTICS: dict[str, dict] = {}  # guarded by _STATE_COND


def record_printer_diagnostics(printers: list[dict], now: float) -> dict:
    """Record USB and CUPS changes observed since the server started."""
    diagnostics = {}
    for printer in printers:
        name = printer["name"]
        if name not in _PRINTER_DIAGNOSTICS and len(_PRINTER_DIAGNOSTICS) >= 128:
            del _PRINTER_DIAGNOSTICS[next(iter(_PRINTER_DIAGNOSTICS))]
        entry = _PRINTER_DIAGNOSTICS.setdefault(
            name, {"usb": None, "last_connected": None, "issue": "", "queue_stopped": None,
                   "accepting": None, "events": []},
        )
        usb = printer["usb_status"]
        events = entry["events"]
        if usb in ("connected", "disconnected") and usb != entry["usb"]:
            entry["usb"] = usb
            if usb == "connected":
                entry["last_connected"] = now
            events.append({"kind": usb, "time": now})
        elif usb == "not_usb":
            entry["usb"] = None
            entry["last_connected"] = None
        if printer.get("state") in ("idle", "processing", "stopped"):
            stopped = printer["state"] == "stopped"
            if stopped != entry["queue_stopped"] and (stopped or entry["queue_stopped"] is not None):
                events.append({"kind": "stopped" if stopped else "enabled", "time": now})
            entry["queue_stopped"] = stopped
        accepting = printer.get("accepting")
        if accepting is not None and accepting != entry["accepting"]:
            if not accepting or entry["accepting"] is not None:
                events.append({"kind": "accepting" if accepting else "rejecting", "time": now})
            entry["accepting"] = accepting
        alert = printer.get("alert") or {}
        issue = printer.get("reason") or (alert.get("raw", "") if alert.get("level") == "err" else "")
        if issue and issue != entry["issue"]:
            events.append({"kind": "issue", "time": now, "detail": issue})
        entry["issue"] = issue
        del events[:-12]
        diagnostics[name] = {"last_connected": entry["last_connected"], "events": list(reversed(events))}
    return diagnostics


def build_state_snapshot() -> dict:
    jobs = list_jobs()
    if any(j.get("state") in ("processing", "pending") for j in jobs):
        mark_print_activity()
    return {
        "system": get_system_info(),
        "printers": list_printers(),
        "jobs": jobs,
    }


def _publish_state(snap: dict, force: bool = False) -> bytes:
    global _STATE_VERSION, _STATE_JSON_BYTES, _STATE_CORE_SIG
    with _STATE_COND:
        snap["diagnostics"] = record_printer_diagnostics(snap["printers"], time.time())
        raw = json.dumps(snap, ensure_ascii=False).encode("utf-8")
        # Ignore uptime-only changes when publishing over SSE.
        sig_obj = {
            "printers": snap["printers"],
            "jobs": snap["jobs"],
            "diagnostics": snap["diagnostics"],
            **{key: snap["system"].get(key) for key in
               ("services", "scan_busy", "auto_add", "raw9100", "gadget", "cups_debug")},
        }
        sig = json.dumps(sig_obj, ensure_ascii=False, sort_keys=True)
        changed = force or (sig != _STATE_CORE_SIG) or not _STATE_JSON_BYTES
        _STATE_JSON_BYTES = raw
        if changed:
            _STATE_CORE_SIG = sig
            _STATE_VERSION += 1
            _STATE_COND.notify_all()
    return raw


def get_cached_state_bytes(force_refresh: bool = False) -> bytes:
    if not force_refresh:
        with _STATE_COND:
            if _STATE_JSON_BYTES:
                return _STATE_JSON_BYTES
    return _publish_state(build_state_snapshot(), force=True)


def trigger_state_refresh() -> None:
    _STATE_TRIGGER.set()


def state_poller_loop() -> None:
    last_full_push = 0.0
    while True:
        try:
            snap = build_state_snapshot()
            now = time.time()
            # Push periodic metrics refresh every 15s even if printers/jobs didn't change
            force_push = (now - last_full_push) >= 15.0
            _publish_state(snap, force=force_push)
            if force_push:
                last_full_push = now
        except Exception:
            pass
        # Poll quickly (2.5s) while a browser tab is open; slow down (15s) when idle
        # so ARM SBCs (e.g. TX3-Mini) dedicate maximum CPU to CUPS & rastertocapt.
        with _STATE_COND:
            interval = 2.5 if _SSE_CLIENTS > 0 else 15.0
        _STATE_TRIGGER.wait(timeout=interval)
        _STATE_TRIGGER.clear()


def discover_devices() -> list[dict]:
    rc, out, _ = run_cmd(["lpinfo", "-l", "-v"], timeout=12)
    devices: list[dict] = []
    if rc == 0:
        cur: dict | None = None
        for raw in out.splitlines():
            line = raw.strip()
            if line.startswith("Device: uri = "):
                if cur and cur.get("uri"):
                    devices.append(cur)
                cur = {"uri": line.split("=", 1)[1].strip(), "class": "", "info": "", "make_model": "", "device_id": ""}
            elif cur and "=" in line:
                k, v = [x.strip() for x in line.split("=", 1)]
                if k == "class":
                    cur["class"] = v
                elif k == "info":
                    cur["info"] = v
                elif k == "make-and-model":
                    cur["make_model"] = v
                elif k == "device-id":
                    cur["device_id"] = v
        if cur and cur.get("uri"):
            devices.append(cur)
    # Keep real connectable printers (usb://, dnssd://, ipp://, socket://, serial://)
    filtered = [
        d for d in devices
        if d["uri"].startswith(("usb://", "dnssd://", "ipp://", "ipps://", "socket://", "hp:/", "hpfax:/", "serial:/"))
    ]
    return filtered


def search_drivers(query: str) -> list[dict]:
    rc, out, _ = run_cmd(["lpinfo", "-m"], timeout=12)
    if rc != 0:
        return []
    tokens = [t.lower() for t in re.split(r"[\s/_-]+", query.strip()) if len(t) >= 2]
    results: list[tuple[int, str, str]] = []
    for line in out.splitlines():
        if " " not in line:
            continue
        model, desc = line.split(" ", 1)
        hay = f"{model} {desc}".lower()
        score = 0
        if not tokens:
            if any(k in hay for k in ("everywhere", "capt", "lbp2900", "brlaser", "foo2", "splix", "raw", "generic")):
                score = 1
        else:
            matched = sum(1 for t in tokens if t in hay)
            if matched == 0:
                continue
            score = matched * 10
            if "capt" in hay and "lbp" in query.lower():
                score += 15
            if "carps" in hay and any(k in query.lower() for k in ("mf31", "mf32", "mf56", "mf57", "d320", "d340", "carps")):
                score += 20
            if any(k in hay for k in ("cnrcups", "mf4100", "ufr")) and any(k in query.lower() for k in ("mf41", "canon", "ufr", "lbp6030")):
                score += 20
            if "brlaser" in hay and "brother" in query.lower():
                score += 15
            if "everywhere" in hay:
                score += 4
        if score > 0:
            results.append((score, model, desc.strip()))
    results.sort(key=lambda x: (-x[0], x[2]))
    out_list = [{"model": m, "desc": d} for _, m, d in results[:40]]
    # Always offer IPP Everywhere & Raw fallback options
    models_seen = {x["model"] for x in out_list}
    if "everywhere" not in models_seen:
        out_list.append({"model": "everywhere", "desc": "IPP Everywhere (Driverless chuẩn)"})
    if "raw" not in models_seen:
        out_list.append({"model": "raw", "desc": "Raw Queue (Truyền thẳng — dùng cho máy in nhiệt / Windows tự render)"})
    return out_list


def read_logs(lines: int = 150, source: str = "cups") -> str:
    n = min(600, max(20, lines))
    src = (source or "cups").strip().lower()

    def cups_err() -> str:
        p = Path("/var/log/cups/error_log")
        if p.is_file():
            data = p.read_text("utf-8", errors="replace").splitlines()
            return "\n".join(data[-n:]) if data else "(CUPS error_log is empty)"
        rc, out, _ = run_cmd(["journalctl", "-u", "cups", "-n", str(n), "--no-pager"], timeout=6)
        return out.strip() or "(CUPS error_log not found)"

    def svc_logs() -> str:
        rc, out, _ = run_cmd(
            ["journalctl", "-u", "airprint-webui", "-u", "cups", "-u", "avahi-daemon", "-u", "airprint-usb-gadget",
             "-n", str(n), "--no-pager"],
            timeout=8,
        )
        return out.strip() if rc == 0 and out.strip() else "(No systemd journal entries)"

    def usb_logs() -> str:
        _, lsusb_out, _ = run_cmd(["lsusb"], timeout=5)
        _, dmesg_out, _ = run_cmd(["dmesg", "-T"], timeout=6)
        filtered = [
            ln for ln in dmesg_out.splitlines()
            if any(k in ln.lower() for k in ("usb", "usblp", "printer", "gadget", "04a9", "03f0", "04f9", "04b8", "capt"))
        ][-n:]
        return "=== lsusb ===\n" + (lsusb_out.strip() or "(none)") + "\n\n=== Kernel USB (dmesg) ===\n" + ("\n".join(filtered) or "(no USB events)")

    if src == "cups":
        _, lp_p, _ = run_cmd(["lpstat", "-p"], timeout=5)
        _, lp_o, _ = run_cmd(["lpstat", "-o"], timeout=5)
        return (
            "=== CUPS Queues ===\n" + (lp_p.strip() or "(no printers)")
            + "\n" + (lp_o.strip() or "(no active jobs)")
            + "\n\n=== /var/log/cups/error_log (latest) ===\n" + cups_err()
        )
    if src == "services":
        return svc_logs()
    if src == "usb":
        return usb_logs()
    # Full diagnostic bundle
    _, lp_p, _ = run_cmd(["lpstat", "-l", "-p"], timeout=6)
    _, lp_v, _ = run_cmd(["lpstat", "-v"], timeout=5)
    return (
        f"AirPrint-Linux-Server Diagnostics · Version {VERSION} · Host {socket.gethostname()} ({get_primary_ip()})\n"
        f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        "=== CUPS Devices & Queues ===\n" + (lp_v.strip() or "(none)") + "\n\n" + (lp_p.strip() or "(none)")
        + "\n\n=== CUPS error_log ===\n" + cups_err()
        + "\n\n=== Systemd Services ===\n" + svc_logs()
        + "\n\n" + usb_logs()
    )


def reset_usb_printers() -> tuple[int, list[str]]:
    """Send USBDEVFS_RESET ioctl to all attached USB printer-class (07) devices."""
    import fcntl  # Linux-only

    USBDEVFS_RESET = 21780
    reset_list: list[str] = []
    for dev in sorted(glob.glob("/sys/bus/usb/devices/*")):
        vp = Path(dev) / "idVendor"
        pp = Path(dev) / "idProduct"
        if not (vp.is_file() and pp.is_file()):
            continue
        # Check if any interface has bInterfaceClass == 07 (Printer)
        is_printer = False
        for cls_f in glob.glob(f"{dev}/*:*/bInterfaceClass"):
            if read_text(cls_f).lower() == "07":
                is_printer = True
                break
        if not is_printer:
            continue
        bus_s = read_text(f"{dev}/busnum")
        num_s = read_text(f"{dev}/devnum")
        if not (bus_s.isdigit() and num_s.isdigit()):
            continue
        node = f"/dev/bus/usb/{int(bus_s):03d}/{int(num_s):03d}"
        vid, pid = read_text(str(vp)), read_text(str(pp))
        try:
            fd = os.open(node, os.O_WRONLY)
            try:
                fcntl.ioctl(fd, USBDEVFS_RESET, 0)
                reset_list.append(f"{vid}:{pid} ({node})")
            finally:
                os.close(fd)
        except OSError:
            pass
    run_cmd(["cancel", "-a"], timeout=6)
    return 0, reset_list


# ---------------------------------------------------------------------------
# SANE Scanner & AirScan (eSCL) engine

def list_scanners(force: bool = False) -> list[dict]:
    if shutil.which("scanimage") is None:
        return []
    now = time.time()
    if not force and (now - _SCANNER_CACHE["ts"]) < 15.0:
        return list(_SCANNER_CACHE["devices"])
    rc, out, _ = run_cmd(["scanimage", "-f", "%d|%v|%m|%t%n"], timeout=18)
    devices: list[dict] = []
    if rc == 0:
        for line in out.splitlines():
            line = line.strip()
            if not line or "|" not in line:
                continue
            parts = line.split("|")
            if len(parts) < 4:
                continue
            dev, vendor, model, stype = [p.strip() for p in parts[:4]]
            # Skip our own eSCL advertisement (localhost, LAN IP, IPv6 link-local, or sane-airscan loopback)
            low_all = f"{dev} {model} {stype}".lower()
            if (
                "airprint linux scanner" in low_all
                or f":{PORT}" in dev
                or "127.0.0.1" in low_all
                or "localhost" in dev.lower()
            ):
                continue
            label = f"{vendor} {model}".strip() or dev
            devices.append({
                "device": dev,
                "vendor": vendor,
                "model": model,
                "type": stype,
                "label": label,
            })
    _SCANNER_CACHE["ts"] = now
    _SCANNER_CACHE["devices"] = devices
    return list(devices)


def list_scans() -> list[dict]:
    items: list[dict] = []
    try:
        files = sorted(SCANS_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
    except OSError:
        return []
    for p in files:
        if not p.is_file() or not RE_SCAN_FILE.match(p.name):
            continue
        st = p.stat()
        ext = p.suffix.lstrip(".").lower()
        items.append({
            "filename": p.name,
            "size": st.st_size,
            "mtime": int(st.st_mtime),
            "time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)),
            "format": "jpeg" if ext == "jpg" else ext,
            "url": f"/api/scans/{p.name}",
        })
    return items[:50]


def prune_old_scans(max_keep: int = 50) -> None:
    try:
        files = sorted(
            [p for p in SCANS_DIR.iterdir() if p.is_file() and RE_SCAN_FILE.match(p.name)],
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for old in files[max_keep:]:
            old.unlink(missing_ok=True)
    except OSError:
        pass


def perform_scan(
    device: str = "",
    dpi: int = 150,
    mode: str = "Color",
    paper: str = "A4",
    source: str = "Flatbed",
    fmt: str = "jpeg",
    save: bool = True,
) -> tuple[bytes, str, dict | None]:
    """Run SANE scanimage and return (file_bytes, content_type, saved_meta)."""
    global SCAN_BUSY
    if shutil.which("scanimage") is None:
        raise RuntimeError("SANE (scanimage) is not installed on this host")
    if dpi not in ALLOWED_SCAN_DPI:
        dpi = 150
    if mode not in ALLOWED_SCAN_MODES:
        mode = "Color"
    if fmt not in ALLOWED_SCAN_FORMATS:
        fmt = "jpeg"

    if not device:
        scanners = list_scanners(force=True)
        if not scanners:
            raise RuntimeError("No SANE scanner detected. Check USB cable or network scanner.")
        device = scanners[0]["device"]

    has_pil = False
    try:
        from PIL import Image  # type: ignore
        has_pil = True
    except ImportError:
        Image = None

    with SCAN_LOCK:
        SCAN_BUSY = True
        try:
            def build_cmd(include_source: bool, include_geom: bool, out_fmt: str) -> list[str]:
                c = ["scanimage", "-d", device, "--resolution", str(dpi), "--mode", mode, f"--format={out_fmt}"]
                if include_source and source in ("Flatbed", "ADF"):
                    c += ["--source", source]
                dims = SCAN_PAPER_MM.get(paper)
                if include_geom and dims:
                    c += ["-l", "0", "-t", "0", "-x", f"{dims[0]:.1f}", "-y", f"{dims[1]:.1f}"]
                return c

            raw_fmt = "pnm" if has_pil else ("png" if fmt == "png" else "jpeg")
            # Try with requested source + geometry; retry gracefully if backend rejects --source or -x/-y
            attempts = [
                (source == "ADF", paper != "Max"),
                (False, paper != "Max"),
                (False, False),
            ]
            last_err = ""
            raw_bytes = b""
            for inc_src, inc_geom in attempts:
                p = subprocess.run(
                    build_cmd(inc_src, inc_geom, raw_fmt),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=180,
                    check=False,
                )
                if p.returncode == 0 and len(p.stdout) > 64:
                    raw_bytes = p.stdout
                    break
                last_err = p.stderr.decode("utf-8", "replace").strip()
            if not raw_bytes:
                raise RuntimeError(last_err or "Scanner failed to return image data")

            if has_pil and Image is not None:
                img = Image.open(io.BytesIO(raw_bytes))
                buf = io.BytesIO()
                if fmt == "jpeg":
                    if img.mode not in ("RGB", "L"):
                        img = img.convert("RGB")
                    img.save(buf, format="JPEG", quality=88, dpi=(dpi, dpi))
                    out_bytes, ctype, ext = buf.getvalue(), "image/jpeg", "jpg"
                elif fmt == "png":
                    img.save(buf, format="PNG", dpi=(dpi, dpi))
                    out_bytes, ctype, ext = buf.getvalue(), "image/png", "png"
                else:
                    if img.mode not in ("RGB", "L"):
                        img = img.convert("RGB")
                    img.save(buf, format="PDF", resolution=float(dpi))
                    out_bytes, ctype, ext = buf.getvalue(), "application/pdf", "pdf"
            else:
                if fmt == "pdf":
                    raise RuntimeError("PDF export requires python3-pil (sudo apt install python3-pil)")
                ext = "png" if raw_fmt == "png" else "jpg"
                ctype = "image/png" if raw_fmt == "png" else "image/jpeg"
                out_bytes = raw_bytes

            meta = None
            if save:
                ts = time.strftime("%Y%m%d_%H%M%S")
                fname = f"scan_{ts}_{dpi}dpi.{ext}"
                out_path = SCANS_DIR / fname
                out_path.write_bytes(out_bytes)
                prune_old_scans(50)
                meta = {
                    "filename": fname,
                    "size": len(out_bytes),
                    "mtime": int(time.time()),
                    "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "format": fmt,
                    "dpi": dpi,
                    "mode": mode,
                    "url": f"/api/scans/{fname}",
                }
            return out_bytes, ctype, meta
        finally:
            SCAN_BUSY = False


def run_auto_pnp(force: bool = True, delay: float = 0.0) -> dict:
    script = SCRIPTS_DIR / "auto-add-usb-printer.py"
    if not script.is_file():
        return {"ok": False, "error": "auto-add-usb-printer.py not found", "added": []}
    cmd = [sys.executable, str(script), "--json", "--delay", str(delay)]
    if force:
        cmd.append("--force")
    rc, out, err = run_cmd(cmd, timeout=45)
    if rc == 0 and out.strip():
        try:
            return json.loads(out.strip().splitlines()[-1])
        except json.JSONDecodeError:
            pass
    return {"ok": rc == 0, "added": [], "error": err.strip() if rc != 0 else ""}


def usb_autopnp_loop() -> None:
    """Recheck USB on topology changes, including in containers without udev."""
    last_devices = None
    attempts = 2
    while True:
        devices = _scan_sysfs_usb_devices()
        if devices is not None and devices != last_devices:
            last_devices = devices
            attempts = 2
        if read_env_flag("AIRPRINT_AUTO_ADD", "1") in ("0", "false", "no", "off"):
            attempts = 2
        elif attempts:
            result = run_auto_pnp(force=False)
            attempts -= 1
            if result.get("added"):
                trigger_state_refresh()
        time.sleep(5)


def run_self_update(apply: bool = False, force: bool = False) -> dict:
    script = SCRIPTS_DIR / "self-update.py"
    if not script.is_file():
        return {"ok": False, "error": "self-update.py not found", "current": VERSION}
    with _UPDATE_LOCK:
        _UPDATE_STATE["busy"] = True
        _UPDATE_STATE["error"] = ""
    try:
        cmd = [sys.executable, str(script), "--apply" if apply else "--check"]
        if apply and force:
            cmd.append("--force")
        rc, out, err = run_cmd(cmd, timeout=90 if apply else 25)
        parsed = {}
        if out.strip():
            try:
                parsed = json.loads(out.strip().splitlines()[-1])
            except json.JSONDecodeError:
                parsed = {}
        if not parsed:
            parsed = {"ok": rc == 0, "current": VERSION, "error": err.strip()}
        with _UPDATE_LOCK:
            for k in ("current", "latest", "update_available", "notes", "source_url", "checked_at"):
                if k in parsed:
                    _UPDATE_STATE[k] = parsed[k]
            _UPDATE_STATE["error"] = str(parsed.get("error") or "")
        return {
            **parsed,
            "auto_update": read_env_flag("AIRPRINT_AUTO_UPDATE", "1") not in ("0", "false", "no", "off"),
        }
    finally:
        with _UPDATE_LOCK:
            _UPDATE_STATE["busy"] = False


def update_watcher_loop() -> None:
    """Periodic GitHub update check (45s after startup, then every 12 hours when idle)."""
    time.sleep(45.0)
    while True:
        try:
            res = run_self_update(apply=False)
            auto_on = read_env_flag("AIRPRINT_AUTO_UPDATE", "1") not in ("0", "false", "no", "off")
            if auto_on and res.get("ok") and res.get("update_available") and not SCAN_BUSY:
                active_jobs = [j for j in list_jobs() if j.get("state") == "active"]
                if not active_jobs:
                    print(f"[auto-update] Applying newer GitHub release {res.get('latest')}...", flush=True)
                    run_self_update(apply=True, force=False)
        except Exception as exc:
            print(f"[auto-update] Check error: {exc}", flush=True)
        time.sleep(12 * 3600)


def escl_capabilities_xml() -> bytes:
    host = socket.gethostname()
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<scan:ScannerCapabilities xmlns:scan="http://schemas.hp.com/imaging/escl/2011/05/03" xmlns:pwg="http://www.pwg.org/schemas/2010/12/sm">
  <pwg:Version>2.63</pwg:Version>
  <pwg:MakeAndModel>AirPrint Linux Scanner ({host})</pwg:MakeAndModel>
  <scan:UUID>{_ESCL_UUID}</scan:UUID>
  <scan:AdminURI>http://{get_primary_ip()}:{PORT}/</scan:AdminURI>
  <scan:Platen>
    <scan:PlatenInputCaps>
      <scan:MinWidth>300</scan:MinWidth>
      <scan:MaxWidth>2550</scan:MaxWidth>
      <scan:MinHeight>300</scan:MinHeight>
      <scan:MaxHeight>3508</scan:MaxHeight>
      <scan:MaxScanRegions>1</scan:MaxScanRegions>
      <scan:SettingProfiles>
        <scan:SettingProfile>
          <scan:ColorModes>
            <scan:ColorMode>RGB24</scan:ColorMode>
            <scan:ColorMode>Grayscale8</scan:ColorMode>
          </scan:ColorModes>
          <scan:DocumentFormats>
            <pwg:DocumentFormat>image/jpeg</pwg:DocumentFormat>
            <pwg:DocumentFormat>application/pdf</pwg:DocumentFormat>
          </scan:DocumentFormats>
          <scan:SupportedResolutions>
            <scan:DiscreteResolutions>
              <scan:DiscreteResolution><scan:XResolution>75</scan:XResolution><scan:YResolution>75</scan:YResolution></scan:DiscreteResolution>
              <scan:DiscreteResolution><scan:XResolution>150</scan:XResolution><scan:YResolution>150</scan:YResolution></scan:DiscreteResolution>
              <scan:DiscreteResolution><scan:XResolution>300</scan:XResolution><scan:YResolution>300</scan:YResolution></scan:DiscreteResolution>
              <scan:DiscreteResolution><scan:XResolution>600</scan:XResolution><scan:YResolution>600</scan:YResolution></scan:DiscreteResolution>
            </scan:DiscreteResolutions>
          </scan:SupportedResolutions>
        </scan:SettingProfile>
      </scan:SettingProfiles>
    </scan:PlatenInputCaps>
  </scan:Platen>
</scan:ScannerCapabilities>'''
    return xml.encode("utf-8")


def escl_status_xml() -> bytes:
    state = "Processing" if SCAN_BUSY else "Idle"
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<scan:ScannerStatus xmlns:scan="http://schemas.hp.com/imaging/escl/2011/05/03" xmlns:pwg="http://www.pwg.org/schemas/2010/12/sm">
  <pwg:Version>2.63</pwg:Version>
  <pwg:State>{state}</pwg:State>
</scan:ScannerStatus>'''
    return xml.encode("utf-8")


class AirPrintHandler(BaseHTTPRequestHandler):
    server_version = f"AirPrintLinux/{VERSION}"

    def log_message(self, fmt: str, *args) -> None:
        return  # Keep journal clean; errors are explicitly logged

    def send_json(self, data: dict | list, status: int = 200, extra_headers: dict[str, str] | None = None) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _session_token(self) -> str:
        return _parse_cookie(self.headers.get("Cookie", ""), AUTH_COOKIE_NAME)

    def _require_auth(self) -> bool:
        if _auth_check_token(self._session_token()):
            return True
        self.send_json({"error": "Authentication required", "auth_required": True}, 401)
        return False

    def read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 256 * 1024:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/api/auth/status":
            cfg, _ = _auth_load()
            authed = _auth_check_token(self._session_token())
            enabled = bool(cfg.get("enabled"))
            self.send_json({
                "version": VERSION,
                "enabled": enabled,
                "authenticated": authed,
                "username": cfg.get("username") or "admin",
                "has_password": bool(cfg.get("password_hash")),
                "recovery_code": (cfg.get("recovery_code") or "") if authed else "",
            })
            return

        if path == "/events" or path.startswith("/api/"):
            if not self._require_auth():
                return

        if path == "/api/state":
            force = (qs.get("refresh") or ["0"])[0] in ("1", "true")
            body = get_cached_state_bytes(force_refresh=force)
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/jobs/status":
            job_id = (qs.get("id") or [""])[0]
            if not RE_JOB_ID.fullmatch(job_id) or "-" not in job_id or len(job_id) > 90:
                self.send_json({"error": "Invalid job ID"}, 400)
                return
            meta = read_cups_job_meta(job_id)
            cached = json.loads(get_cached_state_bytes())
            job = next((j for j in cached["jobs"] if j["id"] == job_id), None)
            self.send_json({"job": {**(job or {}), "id": job_id, **meta} if meta or job else None})
            return
        if path == "/events":
            self.handle_sse_events()
            return
        if path == "/api/discover":
            self.send_json({"devices": discover_devices()})
            return
        if path == "/api/drivers":
            q = (qs.get("q") or [""])[0]
            self.send_json({"drivers": search_drivers(q)})
            return
        if path == "/api/logs":
            n = int((qs.get("n") or ["150"])[0])
            src = (qs.get("source") or ["cups"])[0]
            self.send_json({"logs": read_logs(n, src), "source": src})
            return
        if path == "/api/logs/download":
            txt = read_logs(300, "all").encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="airprint-diagnostics.txt"')
            self.send_header("Content-Length", str(len(txt)))
            self.end_headers()
            self.wfile.write(txt)
            return
        if path == "/api/update/status":
            if (qs.get("refresh") or ["0"])[0] in ("1", "true"):
                res = run_self_update(apply=False)
                self.send_json(res, 200 if res.get("ok") else 502)
            else:
                with _UPDATE_LOCK:
                    snap = dict(_UPDATE_STATE)
                snap["auto_update"] = read_env_flag("AIRPRINT_AUTO_UPDATE", "1") not in ("0", "false", "no", "off")
                self.send_json(snap)
            return
        if path == "/api/scanners":
            force = (qs.get("refresh") or ["0"])[0] in ("1", "true")
            self.send_json({
                "sane_installed": shutil.which("scanimage") is not None,
                "scanners": list_scanners(force=force),
            })
            return
        if path == "/api/scans":
            self.send_json({"scans": list_scans()})
            return
        if path.startswith("/api/scans/"):
            fname = unquote(path[len("/api/scans/"):])
            if not RE_SCAN_FILE.match(fname):
                self.send_json({"error": "Invalid filename"}, 400)
                return
            fpath = SCANS_DIR / fname
            if not fpath.is_file():
                self.send_json({"error": "Scan not found"}, 404)
                return
            data = fpath.read_bytes()
            ctype, _ = mimetypes.guess_type(str(fpath))
            self.send_response(200)
            self.send_header("Content-Type", ctype or "application/octet-stream")
            if (qs.get("download") or ["0"])[0] == "1":
                self.send_header("Content-Disposition", f'attachment; filename="{fname}"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        # AirScan / eSCL endpoints (Apple Image Capture, Mopria, Windows Scan)
        if path == "/eSCL/ScannerCapabilities":
            data = escl_capabilities_xml()
            self.send_response(200)
            self.send_header("Content-Type", "text/xml; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if path == "/eSCL/ScannerStatus":
            data = escl_status_xml()
            self.send_response(200)
            self.send_header("Content-Type", "text/xml; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if path.startswith("/eSCL/ScanJobs/") and path.endswith("/NextDocument"):
            job_id = path[len("/eSCL/ScanJobs/"):-len("/NextDocument")].strip("/")
            with _ESCL_LOCK:
                job = _ESCL_JOBS.get(job_id)
                if not job or job.get("served"):
                    self.send_response(404)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                job["served"] = True
            try:
                data, ctype, _ = perform_scan(
                    dpi=job["dpi"],
                    mode=job["mode"],
                    paper="A4",
                    source="Flatbed",
                    fmt=job["fmt"],
                    save=False,
                )
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except Exception as exc:
                msg = str(exc).encode("utf-8")
                self.send_response(503)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(msg)))
                self.end_headers()
                self.wfile.write(msg)
            return

        # Static assets
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        if rel == "favicon.ico":
            rel = "favicon.svg"
        target = (STATIC_DIR / rel).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            target = STATIC_DIR / "index.html"
        data = target.read_bytes()
        ctype, _ = mimetypes.guess_type(str(target))
        if target.suffix.lower() == ".svg":
            ctype = "image/svg+xml"
        elif not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith(("text/", "application/javascript")):
            ctype += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-cache" if target.name in ("index.html", "app.js", "style.css") else "public, max-age=3600")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/eSCL/ScanJobs/"):
            job_id = path[len("/eSCL/ScanJobs/"):].strip("/")
            with _ESCL_LOCK:
                _ESCL_JOBS.pop(job_id, None)
            self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_json({"error": "Not found"}, 404)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/eSCL/ScanJobs":
            self.handle_escl_create_job()
            return

        public_post = ("/api/auth/login", "/api/auth/logout", "/api/auth/recover")
        if path not in public_post and not self._require_auth():
            return

        if path == "/api/print":
            self.handle_print()
            trigger_state_refresh()
            return

        try:
            body = self.read_json_body()
        except Exception:
            self.send_json({"error": "Invalid JSON payload"}, 400)
            return

        if path == "/api/auth/login":
            self.handle_auth_login(body)
            return
        if path == "/api/auth/logout":
            self.handle_auth_logout()
            return
        if path == "/api/auth/recover":
            self.handle_auth_recover(body)
            return
        if path == "/api/auth/configure":
            self.handle_auth_configure(body)
            return

        if path == "/api/printers/add":
            self.handle_add_printer(body)
        elif path == "/api/printers/rename":
            self.handle_rename_printer(body)
        elif path == "/api/printers/auto-add":
            res = run_auto_pnp(force=True, delay=0.0)
            self.send_json(res, 200 if res.get("ok") else 500)
        elif path == "/api/printers/action":
            self.handle_printer_action(body)
        elif path == "/api/jobs/cancel":
            self.handle_cancel_job(body)
        elif path == "/api/jobs/clear-history":
            self.handle_clear_job_history()
        elif path == "/api/scan":
            self.handle_scan(body)
        elif path == "/api/photocopy":
            self.handle_photocopy(body)
        elif path == "/api/scans/delete":
            self.handle_delete_scan(body)
        elif path == "/api/scans/print":
            self.handle_print_scan(body)
        elif path == "/api/update/apply":
            force = bool(body.get("force", False))
            res = run_self_update(apply=True, force=force)
            self.send_json(res, 200 if res.get("ok") else 500)
        elif path == "/api/system/action":
            self.handle_system_action(body)
        else:
            self.send_json({"error": "Endpoint not found"}, 404)
            return
        trigger_state_refresh()

    def handle_auth_login(self, body: dict) -> None:
        ip = self.client_address[0] if self.client_address else "unknown"
        if _auth_rate_limited(ip):
            self.send_json({"error": "Too many failed login attempts. Try again in 5 minutes."}, 429)
            return
        cfg, mtime = _auth_load()
        if cfg.get("config_error"):
            self.send_json({"error": "Invalid authentication settings. Reset with sudo airprint-passwd set."}, 503)
            return
        if not cfg.get("enabled"):
            self.send_json({"ok": True, "enabled": False})
            return
        pw = str(body.get("password") or "")
        if not _auth_verify_pw(pw, cfg.get("password_hash") or ""):
            _auth_record_fail(ip)
            self.send_json({"error": "Invalid password"}, 401)
            return
        _auth_clear_fail(ip)
        tok = _auth_create_session("webui", mtime)
        cookie = f"{AUTH_COOKIE_NAME}={tok}; Path=/; HttpOnly; SameSite=Lax; Max-Age={AUTH_SESSION_TTL}"
        self.send_json(
            {"ok": True, "recovery_code": cfg.get("recovery_code") or ""},
            extra_headers={"Set-Cookie": cookie},
        )

    def handle_auth_logout(self) -> None:
        tok = self._session_token()
        if tok:
            with _AUTH_LOCK:
                _AUTH_SESSIONS.pop(tok, None)
        cookie = f"{AUTH_COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"
        self.send_json({"ok": True}, extra_headers={"Set-Cookie": cookie})

    def handle_auth_recover(self, body: dict) -> None:
        ip = self.client_address[0] if self.client_address else "unknown"
        if _auth_rate_limited(ip):
            self.send_json({"error": "Too many failed recovery attempts. Try again in 5 minutes."}, 429)
            return
        cfg, _ = _auth_load()
        stored_code = (cfg.get("recovery_code") or "").replace("-", "").replace(" ", "").upper()
        given_code = str(body.get("recovery_code") or "").replace("-", "").replace(" ", "").upper()
        new_pw = str(body.get("new_password") or "").strip()
        if not stored_code or not given_code or not hmac.compare_digest(given_code, stored_code):
            _auth_record_fail(ip)
            self.send_json({"error": "Invalid recovery code"}, 403)
            return
        if len(new_pw) < 4:
            self.send_json({"error": "New password must be at least 4 characters"}, 400)
            return
        _auth_clear_fail(ip)
        cfg["password_hash"] = _auth_hash_pw(new_pw)
        cfg["recovery_code"] = _auth_gen_recovery()
        cfg["enabled"] = True
        new_mtime = _auth_save(cfg)
        with _AUTH_LOCK:
            _AUTH_SESSIONS.clear()
        tok = _auth_create_session(cfg.get("username") or "admin", new_mtime)
        cookie = f"{AUTH_COOKIE_NAME}={tok}; Path=/; HttpOnly; SameSite=Lax; Max-Age={AUTH_SESSION_TTL}"
        self.send_json(
            {"ok": True, "username": cfg.get("username") or "admin", "recovery_code": cfg["recovery_code"]},
            extra_headers={"Set-Cookie": cookie},
        )

    def handle_auth_configure(self, body: dict) -> None:
        action = str(body.get("action") or "").strip()
        cfg, _ = _auth_load()
        was_enabled = bool(cfg.get("enabled"))
        cur_pw = str(body.get("current_password") or "")
        new_pw = str(body.get("new_password") or "").strip()
        username = str(body.get("username") or cfg.get("username") or "admin").strip()
        if not username or len(username) > 32 or any(c.isspace() for c in username):
            self.send_json({"error": "Invalid username (1-32 non-space characters)"}, 400)
            return

        if action == "enable":
            if new_pw:
                if len(new_pw) < 4:
                    self.send_json({"error": "Password must be at least 4 characters"}, 400)
                    return
                cfg["password_hash"] = _auth_hash_pw(new_pw)
            elif not cfg.get("password_hash"):
                self.send_json({"error": "Please set a password (minimum 4 characters)"}, 400)
                return
            cfg["username"] = username
            if not cfg.get("recovery_code"):
                cfg["recovery_code"] = _auth_gen_recovery()
            cfg["enabled"] = True
            new_mtime = _auth_save(cfg)
            tok = _auth_create_session(username, new_mtime)
            cookie = f"{AUTH_COOKIE_NAME}={tok}; Path=/; HttpOnly; SameSite=Lax; Max-Age={AUTH_SESSION_TTL}"
            self.send_json(
                {"ok": True, "enabled": True, "username": username, "recovery_code": cfg["recovery_code"]},
                extra_headers={"Set-Cookie": cookie},
            )
            return

        if action == "change":
            if was_enabled and not _auth_verify_pw(cur_pw, cfg.get("password_hash") or ""):
                self.send_json({"error": "Current password is incorrect"}, 403)
                return
            if len(new_pw) < 4:
                self.send_json({"error": "New password must be at least 4 characters"}, 400)
                return
            cfg["username"] = username
            cfg["password_hash"] = _auth_hash_pw(new_pw)
            if not cfg.get("recovery_code"):
                cfg["recovery_code"] = _auth_gen_recovery()
            cfg["enabled"] = True
            new_mtime = _auth_save(cfg)
            with _AUTH_LOCK:
                _AUTH_SESSIONS.clear()
            tok = _auth_create_session(username, new_mtime)
            cookie = f"{AUTH_COOKIE_NAME}={tok}; Path=/; HttpOnly; SameSite=Lax; Max-Age={AUTH_SESSION_TTL}"
            self.send_json(
                {"ok": True, "enabled": True, "username": username, "recovery_code": cfg["recovery_code"]},
                extra_headers={"Set-Cookie": cookie},
            )
            return

        if action == "disable":
            if was_enabled and not _auth_verify_pw(cur_pw, cfg.get("password_hash") or ""):
                self.send_json({"error": "Current password is incorrect"}, 403)
                return
            cfg["enabled"] = False
            _auth_save(cfg)
            with _AUTH_LOCK:
                _AUTH_SESSIONS.clear()
            cookie = f"{AUTH_COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"
            self.send_json({"ok": True, "enabled": False}, extra_headers={"Set-Cookie": cookie})
            return

        if action == "regen_code":
            if was_enabled and not _auth_verify_pw(cur_pw, cfg.get("password_hash") or ""):
                self.send_json({"error": "Current password is incorrect"}, 403)
                return
            cfg["recovery_code"] = _auth_gen_recovery()
            new_mtime = _auth_save(cfg)
            tok = _auth_create_session(cfg.get("username") or "admin", new_mtime)
            cookie = f"{AUTH_COOKIE_NAME}={tok}; Path=/; HttpOnly; SameSite=Lax; Max-Age={AUTH_SESSION_TTL}"
            self.send_json(
                {"ok": True, "recovery_code": cfg["recovery_code"]},
                extra_headers={"Set-Cookie": cookie},
            )
            return

        self.send_json({"error": "Invalid auth action"}, 400)

    def handle_sse_events(self) -> None:
        global _SSE_CLIENTS
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache, no-transform")
        self.send_header("Connection", "keep-alive")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()
        with _STATE_COND:
            _SSE_CLIENTS += 1
        trigger_state_refresh()
        try:
            initial = get_cached_state_bytes(force_refresh=False)
            with _STATE_COND:
                last_ver = _STATE_VERSION
            self.wfile.write(b"retry: 3000\nevent: state\ndata: " + initial + b"\n\n")
            self.wfile.flush()
            while True:
                with _STATE_COND:
                    if _STATE_VERSION == last_ver:
                        _STATE_COND.wait(timeout=15.0)
                    cur_ver = _STATE_VERSION
                    payload = _STATE_JSON_BYTES
                if cur_ver != last_ver and payload:
                    last_ver = cur_ver
                    self.wfile.write(b"event: state\ndata: " + payload + b"\n\n")
                else:
                    self.wfile.write(b": ping\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
            return
        finally:
            with _STATE_COND:
                _SSE_CLIENTS = max(0, _SSE_CLIENTS - 1)

    def handle_escl_create_job(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(min(length, 65536)) if length > 0 else b""
        dpi, mode, fmt = 150, "Color", "jpeg"
        try:
            if raw:
                root = ET.fromstring(raw)
                for el in root.iter():
                    tag = el.tag.split("}")[-1]
                    txt = (el.text or "").strip()
                    if tag == "XResolution" and txt.isdigit():
                        v = int(txt)
                        dpi = v if v in ALLOWED_SCAN_DPI else 150
                    elif tag == "ColorMode":
                        if "Gray" in txt:
                            mode = "Gray"
                        elif "Black" in txt:
                            mode = "Lineart"
                        else:
                            mode = "Color"
                    elif tag == "DocumentFormat":
                        fmt = "pdf" if "pdf" in txt.lower() else "jpeg"
        except Exception:
            pass
        job_id = uuid.uuid4().hex[:12]
        with _ESCL_LOCK:
            # Keep job table bounded
            if len(_ESCL_JOBS) > 20:
                _ESCL_JOBS.clear()
            _ESCL_JOBS[job_id] = {"dpi": dpi, "mode": mode, "fmt": fmt, "served": False, "ts": time.time()}
        host_hdr = self.headers.get("Host") or f"{get_primary_ip()}:{PORT}"
        self.send_response(201)
        self.send_header("Location", f"http://{host_hdr}/eSCL/ScanJobs/{job_id}")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def handle_scan(self, body: dict) -> None:
        device = str(body.get("device") or "").strip()
        dpi = int(body.get("dpi") or 150)
        mode = str(body.get("mode") or "Color").strip()
        paper = str(body.get("paper") or "A4").strip()
        source = str(body.get("source") or "Flatbed").strip()
        fmt = str(body.get("format") or "jpeg").strip().lower()
        try:
            _, _, meta = perform_scan(device=device, dpi=dpi, mode=mode, paper=paper, source=source, fmt=fmt, save=True)
            self.send_json({"ok": True, "scan": meta})
        except Exception as exc:
            self.send_json({"error": str(exc)}, 500)

    def handle_photocopy(self, body: dict) -> None:
        device = str(body.get("device") or "").strip()
        printer = str(body.get("printer") or "").strip()
        if printer and not RE_PRINTER.match(printer):
            self.send_json({"error": "Invalid printer name"}, 400)
            return
        dpi = int(body.get("dpi") or 300)
        mode = str(body.get("mode") or "Gray").strip()
        paper = str(body.get("paper") or "A4").strip()
        source = str(body.get("source") or "Flatbed").strip()
        copies = max(1, min(20, int(body.get("copies") or 1)))
        try:
            _, _, meta = perform_scan(device=device, dpi=dpi, mode=mode, paper=paper, source=source, fmt="jpeg", save=True)
            assert meta is not None
            fpath = SCANS_DIR / meta["filename"]
            cmd = ["lp"]
            if printer:
                cmd += ["-d", printer]
            cmd += ["-n", str(copies), "-t", f"Photocopy {meta['filename']}", "-o", "fit-to-page"]
            if paper in ALLOWED_MEDIA:
                cmd += ["-o", f"media={paper}"]
            if mode != "Color":
                cmd += ["-o", "ColorModel=Gray", "-o", "print-color-mode=monochrome"]
            cmd.append(str(fpath))
            rc, out, err = run_cmd(cmd, timeout=30)
            if rc != 0:
                self.send_json({"error": err.strip() or out.strip() or "Failed to send photocopy to printer"}, 500)
                return
            self.send_json({"ok": True, "scan": meta, "message": out.strip() or "Photocopy sent to printer"})
        except Exception as exc:
            self.send_json({"error": str(exc)}, 500)

    def handle_delete_scan(self, body: dict) -> None:
        fname = str(body.get("filename") or "").strip()
        if not RE_SCAN_FILE.match(fname):
            self.send_json({"error": "Invalid filename"}, 400)
            return
        fpath = SCANS_DIR / fname
        if fpath.is_file():
            fpath.unlink(missing_ok=True)
        self.send_json({"ok": True})

    def handle_print_scan(self, body: dict) -> None:
        fname = str(body.get("filename") or "").strip()
        printer = str(body.get("printer") or "").strip()
        copies = max(1, min(99, int(body.get("copies") or 1)))
        if not RE_SCAN_FILE.match(fname):
            self.send_json({"error": "Invalid filename"}, 400)
            return
        if printer and not RE_PRINTER.match(printer):
            self.send_json({"error": "Invalid printer name"}, 400)
            return
        fpath = SCANS_DIR / fname
        if not fpath.is_file():
            self.send_json({"error": "Scan file not found"}, 404)
            return
        cmd = ["lp"]
        if printer:
            cmd += ["-d", printer]
        cmd += ["-n", str(copies), "-t", fname, "-o", "fit-to-page", "-o", "media=A4", str(fpath)]
        rc, out, err = run_cmd(cmd, timeout=30)
        if rc != 0:
            self.send_json({"error": err.strip() or out.strip() or "Failed to print scan"}, 500)
            return
        self.send_json({"ok": True, "message": out.strip() or "Sent scan to printer"})

    def handle_print(self) -> None:
        ctype = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in ctype:
            self.send_json({"error": "Yêu cầu multipart/form-data"}, 400)
            return
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > MAX_UPLOAD_BYTES:
            self.send_json({"error": f"Tệp quá lớn (tối đa {MAX_UPLOAD_BYTES // (1024*1024)} MB)"}, 413)
            return

        raw_body = self.rfile.read(length)
        msg = BytesParser(policy=email_policy).parsebytes(
            f"Content-Type: {ctype}\r\nMIME-Version: 1.0\r\n\r\n".encode("latin-1") + raw_body
        )
        fields: dict[str, str] = {}
        file_bytes: bytes | None = None
        filename = "document.pdf"
        if msg.is_multipart():
            for part in msg.iter_parts():
                name = part.get_param("name", header="content-disposition")
                if not name:
                    continue
                fname = part.get_filename()
                if name == "file" and fname is not None:
                    filename = Path(fname or "document.pdf").name
                    file_bytes = part.get_payload(decode=True) or b""
                else:
                    payload = part.get_payload(decode=True) or b""
                    fields[name] = payload.decode("utf-8", "replace")
        if file_bytes is None:
            self.send_json({"error": "Thiếu tệp cần in"}, 400)
            return
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_EXTS:
            self.send_json({"error": f"Định dạng {ext or 'không rõ'} chưa hỗ trợ"}, 400)
            return

        printer = (fields.get("printer") or "").strip()
        if printer and not RE_PRINTER.match(printer):
            self.send_json({"error": "Tên máy in không hợp lệ"}, 400)
            return

        copies_s = (fields.get("copies") or "1").strip()
        copies = max(1, min(99, int(copies_s) if copies_s.isdigit() else 1))
        media = (fields.get("media") or "A4").strip()
        sides = (fields.get("sides") or "one-sided").strip()
        nup = (fields.get("nup") or "1").strip()
        orient = (fields.get("orientation") or "auto").strip()
        page_set = (fields.get("page_set") or "all").strip()
        page_ranges = (fields.get("page_ranges") or "").strip()
        reverse = (fields.get("reverse") or "").lower() in ("1", "true", "on")
        fit = (fields.get("fit") or "1").lower() in ("1", "true", "on")
        color_mode = (fields.get("color") or "mono").strip()

        cmd = ["lp"]
        if printer:
            cmd += ["-d", printer]
        cmd += ["-n", str(copies), "-t", filename[:80]]
        if media in ALLOWED_MEDIA:
            cmd += ["-o", f"media={media}"]
        if sides in ALLOWED_SIDES:
            cmd += ["-o", f"sides={sides}"]
        if nup in ALLOWED_NUP and nup != "1":
            cmd += ["-o", f"number-up={nup}"]
        if orient in ALLOWED_ORIENT and orient != "auto":
            cmd += ["-o", f"orientation-requested={orient}"]
        if page_set in ("odd", "even"):
            cmd += ["-o", f"page-set={page_set}"]
        if page_ranges and RE_RANGE.match(page_ranges):
            cmd += ["-o", f"page-ranges={page_ranges.replace(' ', '')}"]
        if reverse:
            cmd += ["-o", "outputorder=reverse"]
        if fit:
            cmd += ["-o", "fit-to-page"]
        if color_mode == "mono":
            cmd += ["-o", "ColorModel=Gray", "-o", "print-color-mode=monochrome"]
        elif color_mode == "color":
            cmd += ["-o", "ColorModel=RGB", "-o", "print-color-mode=color"]

        # Fast image prescaling + direct PDF export via Pillow (bypasses heavy CUPS imagetopdf
        # & shrinks 12MP+ smartphone photos to 300 dpi A4 max before Ghostscript/Poppler).
        if ext in (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"):
            try:
                from PIL import Image, ImageOps
                img = Image.open(io.BytesIO(file_bytes))
                img = ImageOps.exif_transpose(img)
                max_dim = 2480
                if max(img.size) > max_dim:
                    img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
                if color_mode == "mono":
                    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                        bg = Image.new("RGB", img.size, (255, 255, 255))
                        rgba = img.convert("RGBA")
                        bg.paste(rgba, mask=rgba.split()[3])
                        img = bg.convert("L")
                    else:
                        img = img.convert("L")
                elif img.mode != "RGB":
                    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                        bg = Image.new("RGB", img.size, (255, 255, 255))
                        rgba = img.convert("RGBA")
                        bg.paste(rgba, mask=rgba.split()[3])
                        img = bg
                    else:
                        img = img.convert("RGB")
                pdf_buf = io.BytesIO()
                img.save(pdf_buf, format="PDF", resolution=300.0)
                file_bytes = pdf_buf.getvalue()
                ext = ".pdf"
            except Exception:
                pass

        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(prefix="airprint_", suffix=ext, delete=False) as tf:
                tf.write(file_bytes)
                tmp_path = tf.name
            cmd.append(tmp_path)
            rc, out, err = run_cmd(cmd, timeout=30)
            if rc != 0:
                self.send_json({"error": err.strip() or out.strip() or "Gửi lệnh in thất bại"}, 500)
                return
            self.send_json({"ok": True, "message": out.strip() or "Đã gửi lệnh in tới CUPS"})
        finally:
            if tmp_path:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

    def handle_add_printer(self, body: dict) -> None:
        name = str(body.get("name") or "").strip()
        uri = str(body.get("uri") or "").strip()
        model = str(body.get("model") or "everywhere").strip()
        desc = str(body.get("description") or name).strip()[:96]
        location = str(body.get("location") or "Armbian Print Server").strip()[:64]
        make_default = bool(body.get("default", True))

        if not RE_PRINTER.match(name):
            self.send_json({"error": "Tên máy in chỉ dùng chữ không dấu, số, dấu gạch dưới hoặc gạch ngang (tối đa 64 ký tự)"}, 400)
            return
        if not uri.startswith(("usb://", "dnssd://", "ipp://", "ipps://", "socket://", "lpd://", "hp:/")):
            self.send_json({"error": "URI thiết bị không hợp lệ"}, 400)
            return

        cmd = ["lpadmin", "-p", name, "-E", "-v", uri, "-D", desc, "-L", location, "-o", "printer-is-shared=true"]
        if model and model != "raw":
            cmd += ["-m", model]
        rc, out, err = run_cmd(cmd, timeout=20)
        if rc != 0:
            self.send_json({"error": err.strip() or out.strip() or "lpadmin thất bại"}, 500)
            return
        run_cmd(["cupsenable", name], timeout=5)
        run_cmd(["cupsaccept", name], timeout=5)
        if make_default:
            run_cmd(["lpadmin", "-d", name], timeout=5)
        self.send_json({"ok": True, "name": name, "message": f"Added printer {name} and shared via AirPrint"})

    def handle_rename_printer(self, body: dict) -> None:
        old_name = str(body.get("old_name") or "").strip()
        new_name = str(body.get("new_name") or old_name).strip()
        desc = str(body.get("description") or new_name).strip()[:96]
        location = str(body.get("location") or "").strip()[:64]

        if not RE_PRINTER.match(old_name) or not RE_PRINTER.match(new_name):
            self.send_json({"error": "Queue ID must use ASCII letters, digits, '.', '_' or '-' (max 64 chars)"}, 400)
            return

        printers = list_printers()
        current = next((p for p in printers if p["name"] == old_name), None)
        if not current:
            self.send_json({"error": f"Printer '{old_name}' not found"}, 404)
            return

        if new_name == old_name:
            cmd = ["lpadmin", "-p", old_name, "-D", desc]
            if location:
                cmd += ["-L", location]
            rc, out, err = run_cmd(cmd, timeout=15)
            if rc != 0:
                self.send_json({"error": err.strip() or out.strip() or "Failed to update printer name"}, 500)
                return
            self.send_json({"ok": True, "name": old_name, "description": desc, "location": location})
            return

        if any(p["name"] == new_name for p in printers):
            self.send_json({"error": f"Printer queue '{new_name}' already exists"}, 409)
            return

        uri = current.get("uri") or ""
        if not uri:
            self.send_json({"error": "Cannot read existing printer URI"}, 500)
            return

        ppd_src = Path(f"/etc/cups/ppd/{old_name}.ppd")
        tmp_ppd: str | None = None
        try:
            cmd = ["lpadmin", "-p", new_name, "-E", "-v", uri, "-D", desc, "-o", "printer-is-shared=true"]
            if location:
                cmd += ["-L", location]
            if ppd_src.is_file():
                with tempfile.NamedTemporaryFile(prefix="airprint_ppd_", suffix=".ppd", delete=False) as tf:
                    tf.write(ppd_src.read_bytes())
                    tmp_ppd = tf.name
                cmd += ["-P", tmp_ppd]
            rc, out, err = run_cmd(cmd, timeout=20)
            if rc != 0:
                self.send_json({"error": err.strip() or out.strip() or "Failed to create renamed queue"}, 500)
                return
            if current.get("state") == "stopped":
                run_cmd(["cupsdisable", new_name], timeout=5)
            else:
                run_cmd(["cupsenable", new_name], timeout=5)
            run_cmd(["cupsaccept", new_name], timeout=5)
            if current.get("default"):
                run_cmd(["lpadmin", "-d", new_name], timeout=5)
            RAW9100.rename_printer(old_name, new_name)
            run_cmd(["lpadmin", "-x", old_name], timeout=10)
            self.send_json({"ok": True, "name": new_name, "description": desc, "location": location})
        finally:
            if tmp_ppd:
                try:
                    os.unlink(tmp_ppd)
                except OSError:
                    pass

    def handle_printer_action(self, body: dict) -> None:
        name = str(body.get("name") or "").strip()
        action = str(body.get("action") or "").strip()
        if not RE_PRINTER.match(name):
            self.send_json({"error": "Tên máy in không hợp lệ"}, 400)
            return

        if action == "default":
            rc, _, err = run_cmd(["lpadmin", "-d", name], timeout=8)
        elif action == "enable":
            rc, _, err = run_cmd(["cupsenable", name], timeout=8)
            run_cmd(["cupsaccept", name], timeout=5)
        elif action == "pause":
            rc, _, err = run_cmd(["cupsdisable", name], timeout=8)
        elif action == "clear":
            rc, _, err = run_cmd(["cancel", "-a", name], timeout=8)
        elif action == "delete":
            rc, _, err = run_cmd(["lpadmin", "-x", name], timeout=8)
            if rc == 0:
                RAW9100.forget_printer(name)
        elif action == "test":
            test_pdf = "/usr/share/cups/data/testprint"
            if Path(test_pdf).exists():
                rc, out, err = run_cmd(["lp", "-d", name, "-t", "AirPrint Test Page", test_pdf], timeout=15)
            else:
                txt = (
                    f"=== AIRPRINT LINUX TEST PAGE ===\n"
                    f"Printer : {name}\n"
                    f"Host    : {socket.gethostname()} ({get_primary_ip()})\n"
                    f"Version : {VERSION}\n"
                    f"Time    : {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                    f"Status  : OK\n"
                ).encode("utf-8")
                rc, out, err = run_cmd(["lp", "-d", name, "-t", "AirPrint Test Page"], timeout=15, input_bytes=txt)
        else:
            self.send_json({"error": "Hành động không hợp lệ"}, 400)
            return

        if rc != 0:
            self.send_json({"error": err.strip() or f"Thao tác {action} thất bại"}, 500)
            return
        result = {"ok": True}
        if action == "test":
            match = re.search(rf"(?<!\S)({re.escape(name)}-[0-9]+)(?!\S)", out, re.IGNORECASE)
            result["job_id"] = match.group(1) if match else ""
        self.send_json(result)

    def handle_cancel_job(self, body: dict) -> None:
        job_id = str(body.get("id") or "").strip()
        if not RE_JOB_ID.match(job_id):
            self.send_json({"error": "Mã lệnh in không hợp lệ"}, 400)
            return
        rc, _, err = run_cmd(["cancel", job_id], timeout=8)
        if rc != 0:
            self.send_json({"error": err.strip() or "Không hủy được lệnh in"}, 500)
            return
        self.send_json({"ok": True})

    def handle_clear_job_history(self) -> None:
        rc, _, err = run_cmd(["cancel", "-a", "-x"], timeout=10)
        if rc != 0:
            self.send_json({"error": err.strip() or "Failed to clear print job history"}, 500)
            return
        self.send_json({"ok": True})

    def handle_system_action(self, body: dict) -> None:
        action = str(body.get("action") or "").strip()
        if action == "restart_cups":
            rc, _, err = run_cmd(["systemctl", "restart", "cups", "avahi-daemon"], timeout=20)
        elif action == "gadget_start":
            rc, _, err = run_cmd(["systemctl", "start", "airprint-usb-gadget"], timeout=15)
        elif action == "gadget_stop":
            rc, _, err = run_cmd(["systemctl", "stop", "airprint-usb-gadget"], timeout=15)
        elif action == "auto_add_on":
            ok = write_env_flag("AIRPRINT_AUTO_ADD", "1")
            rc, err = (0, "") if ok else (1, "Cannot write /etc/default/airprint-linux")
        elif action == "auto_add_off":
            ok = write_env_flag("AIRPRINT_AUTO_ADD", "0")
            rc, err = (0, "") if ok else (1, "Cannot write /etc/default/airprint-linux")
        elif action == "raw9100_on":
            ok = write_env_flag("AIRPRINT_RAW9100", "1")
            if ok:
                list_printers()
                trigger_state_refresh()
            rc, err = (0, "") if ok else (1, "Cannot write /etc/default/airprint-linux")
        elif action == "raw9100_off":
            ok = write_env_flag("AIRPRINT_RAW9100", "0")
            if ok:
                RAW9100.stop_all()
                RAW9100.sync([])
                trigger_state_refresh()
            rc, err = (0, "") if ok else (1, "Cannot write /etc/default/airprint-linux")
        elif action == "auto_update_on":
            ok = write_env_flag("AIRPRINT_AUTO_UPDATE", "1")
            rc, err = (0, "") if ok else (1, "Cannot write /etc/default/airprint-linux")
        elif action == "auto_update_off":
            ok = write_env_flag("AIRPRINT_AUTO_UPDATE", "0")
            rc, err = (0, "") if ok else (1, "Cannot write /etc/default/airprint-linux")
        elif action == "gadget_raw_on":
            ok = write_env_flag("AIRPRINT_GADGET_RAW", "1")
            if ok and get_service_state("airprint-usb-gadget") == "active":
                run_cmd(["systemctl", "restart", "airprint-usb-gadget"], timeout=15)
            rc, err = (0, "") if ok else (1, "Cannot write /etc/default/airprint-linux")
        elif action == "gadget_raw_off":
            ok = write_env_flag("AIRPRINT_GADGET_RAW", "0")
            if ok and get_service_state("airprint-usb-gadget") == "active":
                run_cmd(["systemctl", "restart", "airprint-usb-gadget"], timeout=15)
            rc, err = (0, "") if ok else (1, "Cannot write /etc/default/airprint-linux")
        elif action == "cups_debug_on":
            rc, _, err = run_cmd(["cupsctl", "--debug-logging"], timeout=10)
        elif action == "cups_debug_off":
            rc, _, err = run_cmd(["cupsctl", "--no-debug-logging"], timeout=10)
        elif action == "reset_usb_printers":
            rc, reset_list = reset_usb_printers()
            self.send_json({"ok": True, "reset": reset_list})
            return
        else:
            self.send_json({"error": "Invalid system action"}, 400)
            return
        if rc != 0:
            self.send_json({"error": err.strip() or f"Action {action} failed"}, 500)
            return
        self.send_json({"ok": True})


class AirPrintHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    try:
        _auth_load(migrate=True)
    except OSError as exc:
        print(f"[auth] Could not remove legacy plaintext password: {exc}", file=sys.stderr, flush=True)
    threading.Thread(target=usb_autopnp_loop, daemon=True).start()
    threading.Thread(target=state_poller_loop, daemon=True).start()
    threading.Thread(target=update_watcher_loop, daemon=True).start()
    server = AirPrintHTTPServer((HOST, PORT), AirPrintHandler)
    print(f"AirPrint Linux {VERSION} listening on http://{HOST}:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        RAW9100.stop_all()
        server.server_close()


if __name__ == "__main__":
    main()
