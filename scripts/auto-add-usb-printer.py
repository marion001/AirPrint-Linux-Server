#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""USB Plug-and-Play auto-installer for CUPS + AirPrint.

Triggered by udev (99-airprint-usb-autopnp.rules), on service startup, or via
the Web UI button. Discovers newly attached USB printers (`lpinfo -l -v`),
matches the highest-scoring open-source PPD driver, creates a shared CUPS
queue, and enables AirPrint/mDNS automatically without duplicate queues.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ENV_FILE = Path("/etc/default/airprint-linux")
LOCK_FILE = Path("/run/airprint-autopnp.lock")


def read_env_flag(key: str, default: str = "1") -> str:
    val = os.environ.get(key)
    if val is not None:
        return val.strip()
    if ENV_FILE.is_file():
        for line in ENV_FILE.read_text("utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == key:
                return v.strip().strip('"').strip("'")
    return default


def run_cmd(args: list[str], timeout: int = 20) -> tuple[int, str, str]:
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        return p.returncode, p.stdout, p.stderr
    except Exception as exc:
        return 1, "", str(exc)


def existing_queues() -> tuple[set[str], set[str]]:
    rc, out, _ = run_cmd(["lpstat", "-v"], timeout=8)
    names: set[str] = set()
    uris: set[str] = set()
    if rc == 0:
        for line in out.splitlines():
            m = re.match(r"^device for\s+(\S+):\s+(.+)$", line.strip())
            if m:
                names.add(m.group(1))
                uris.add(m.group(2).strip())
    return names, uris


def discover_usb_printers() -> list[dict]:
    rc, out, _ = run_cmd(["lpinfo", "-l", "-v"], timeout=15)
    if rc != 0:
        return []
    devices: list[dict] = []
    cur: dict | None = None
    for raw in out.splitlines():
        line = raw.strip()
        if line.startswith("Device: uri = "):
            if cur and cur.get("uri"):
                devices.append(cur)
            cur = {"uri": line.split("=", 1)[1].strip(), "info": "", "make_model": "", "device_id": ""}
        elif cur and "=" in line:
            k, v = [x.strip() for x in line.split("=", 1)]
            if k == "info":
                cur["info"] = v
            elif k == "make-and-model":
                cur["make_model"] = v
            elif k == "device-id":
                cur["device_id"] = v
    if cur and cur.get("uri"):
        devices.append(cur)
    return [d for d in devices if d["uri"].startswith(("usb://", "hp:/"))]


def parse_device_id(device_id: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in device_id.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def choose_best_ppd(make_model: str, device_id: str, uri: str, all_models: list[tuple[str, str]]) -> tuple[str, str]:
    id_map = parse_device_id(device_id)
    mfg = id_map.get("MFG", id_map.get("MANUFACTURER", ""))
    mdl = id_map.get("MDL", id_map.get("MODEL", ""))
    cmd = id_map.get("CMD", id_map.get("COMMAND SET", "")).upper()

    query = " ".join(x for x in (mfg, mdl, make_model) if x).strip()
    q_low = query.lower()
    raw_tokens = [t.lower() for t in re.split(r"[\s/_-]+", query) if len(t) >= 2]
    # Keep unique tokens; also add hyphen-stripped model codes (e.g. LBP-2900 -> lbp2900)
    tokens: list[str] = []
    for t in raw_tokens:
        if t not in tokens and t not in ("usb", "printer", "device", "series", "inc", "corp"):
            tokens.append(t)
    compact_mdl = re.sub(r"[^a-z0-9]", "", mdl.lower())
    if len(compact_mdl) >= 4 and compact_mdl not in tokens:
        tokens.append(compact_mdl)
    # Canon MF4120/MF4122/MF4140/MF4150 share the MF4100 series UFR II LT PPD (CNRCUPSMF4100*.ppd)
    if any(k in q_low or k in compact_mdl for k in ("mf4110", "mf4120", "mf4122", "mf4140", "mf4150", "mf4100")):
        for alias in ("mf4100", "cnrcupsmf4100"):
            if alias not in tokens:
                tokens.append(alias)

    # Known thermal receipt/label printers without standard CUPS PPD -> Raw queue
    if any(k in q_low for k in ("xprinter", "gprinter", "rongta", "hprt", "pos-58", "pos-80", "xp-420", "xp-58", "xp-80")):
        if not any(k in cmd for k in ("PCL", "POSTSCRIPT", "PWG", "URF")):
            return "raw", "Raw Queue (Thermal / Direct)"

    best_score = -1
    best_pair = ("everywhere", "IPP Everywhere (Driverless)")

    for model, desc in all_models:
        hay = f"{model} {desc}".lower()
        hay_compact = re.sub(r"[^a-z0-9]", "", hay)
        matched = 0
        for t in tokens:
            if t in hay or (len(t) >= 4 and t in hay_compact):
                matched += 1
        if matched == 0:
            continue

        score = matched * 12
        # Avoid driverless LAN entries for a local USB device
        if model.startswith("driverless:"):
            score -= 40
        # Avoid drivers requiring proprietary HPLIP plugin when open-source foo2zjs exists
        if "requires proprietary plugin" in hay:
            score -= 25
        if "(recommended)" in hay:
            score += 12
        if "captdriver/" in hay and ("lbp" in q_low or "capt" in cmd.lower()):
            score += 55
        if "carps" in hay and any(k in q_low for k in ("mf3110", "mf3220", "mf3240", "mf5630", "mf5650", "mf5730", "mf5750", "mf5770", "d320", "d340", "carps")):
            score += 55
        if any(k in hay for k in ("cnrcups", "ufr2", "ufrii", "carps2")) and ("canon" in q_low or "mf41" in q_low or "lbp6030" in q_low or "ufr" in cmd.lower()):
            score += 50
        if "foo2zjs" in hay and any(k in q_low for k in ("p1102", "p1566", "p1606", "m1132", "m1212", "m12a", "1018", "1020", "p1005", "p1006", "p1007", "p1008", "p1505", "m1005", "m1120")):
            score += 45
        if "brlaser" in hay and "brother" in q_low:
            score += 35
        if "splix" in hay and any(k in q_low for k in ("samsung", "xerox", "dell", "toshiba")):
            score += 30
        if "escpr" in hay and "epson" in q_low:
            score += 25
        if "ptouch" in hay and ("ql-" in q_low or "pt-" in q_low):
            score += 35
        if "dymo" in hay and "dymo" in q_low:
            score += 35
        if "gutenprint" in hay and any(k in q_low for k in ("pixma", "mg", "mp", "mx", "epson", "lq-")):
            score += 18

        if score > best_score:
            best_score = score
            best_pair = (model, desc)

    if best_score < 20:
        if any(k in cmd for k in ("PWG", "URF", "PDF", "IPP")):
            return "everywhere", "IPP Everywhere (Driverless)"
        if any(k in cmd for k in ("POSTSCRIPT", "PS", "BR-SCRIPT", "KPDL")):
            return "drv:///sample.drv/generic.ppd", "Generic PostScript"
        if any(k in cmd for k in ("PCL", "PCL5", "PCLXL")):
            return "drv:///sample.drv/generpcl.ppd", "Generic PCL Laser"
        if best_score < 12:
            return "raw", "Raw Queue (Fallback)"
    return best_pair


def make_queue_name(make_model: str, device_id: str, used: set[str]) -> str:
    id_map = parse_device_id(device_id)
    mfg = id_map.get("MFG", id_map.get("MANUFACTURER", ""))
    mdl = id_map.get("MDL", id_map.get("MODEL", ""))
    raw_name = f"{mfg}_{mdl}" if (mfg and mdl and mfg.lower() not in mdl.lower()) else (mdl or make_model or "USB_Printer")
    clean = re.sub(r"[^A-Za-z0-9._-]+", "_", raw_name).strip("_.-")[:48] or "USB_Printer"
    if not clean[0].isalnum():
        clean = "P_" + clean
    candidate = clean
    idx = 2
    while candidate in used:
        candidate = f"{clean[:44]}_{idx}"
        idx += 1
    used.add(candidate)
    return candidate


def extract_usb_serial(uri: str) -> str:
    m = re.search(r"[?&]serial=([^&\s]+)", uri or "", re.IGNORECASE)
    return m.group(1).strip().lower() if m else ""


def is_placeholder_usb_device(dev: dict) -> bool:
    uri_low = (dev.get("uri") or "").lower()
    mm_low = (dev.get("make_model") or "").strip().lower()
    id_map = parse_device_id(dev.get("device_id") or "")
    mdl = id_map.get("MDL", id_map.get("MODEL", "")).strip()
    # Canon CAPT printers briefly advertise "CAPT USB Device" / "Unknown" while waking up
    if not mdl and (mm_low in ("", "unknown") or "capt%20usb%20device" in uri_low or "capt usb device" in uri_low):
        return True
    return False


def auto_add_all(delay: float = 0.0, force: bool = False) -> dict:
    if not force and read_env_flag("AIRPRINT_AUTO_ADD", "1") in ("0", "false", "no", "off"):
        return {"ok": True, "skipped": True, "added": [], "reason": "auto-add disabled"}

    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    lock_fd = open(LOCK_FILE, "w", encoding="utf-8")
    try:
        fcntl.flock(lock_fd.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock_fd.close()
        return {"ok": True, "skipped": True, "added": [], "reason": "already running"}

    try:
        if delay > 0:
            time.sleep(delay)

        used_names, used_uris = existing_queues()
        used_serials = {s for u in used_uris if len(s := extract_usb_serial(u)) >= 4}
        usb_devices = discover_usb_printers()
        pending: list[dict] = []
        seen_serials = set(used_serials)
        for d in usb_devices:
            if d["uri"] in used_uris:
                continue
            ser = extract_usb_serial(d["uri"])
            if len(ser) >= 4 and ser in seen_serials:
                continue
            if is_placeholder_usb_device(d):
                continue
            if len(ser) >= 4:
                seen_serials.add(ser)
            pending.append(d)
        if not pending:
            return {"ok": True, "added": [], "found_usb": len(usb_devices)}

        rc_m, out_m, _ = run_cmd(["lpinfo", "-m"], timeout=20)
        all_models: list[tuple[str, str]] = []
        if rc_m == 0:
            for line in out_m.splitlines():
                if " " in line:
                    m, desc = line.split(" ", 1)
                    all_models.append((m.strip(), desc.strip()))

        has_default = run_cmd(["lpstat", "-d"], timeout=5)[0] == 0 and "no system default" not in run_cmd(["lpstat", "-d"], timeout=5)[1].lower()
        added: list[dict] = []

        for dev in pending:
            name = make_queue_name(dev["make_model"], dev["device_id"], used_names)
            model, desc = choose_best_ppd(dev["make_model"], dev["device_id"], dev["uri"], all_models)
            label = (dev["make_model"] or dev["info"] or name)[:96]
            cmd = [
                "lpadmin", "-p", name, "-E",
                "-v", dev["uri"],
                "-D", label,
                "-L", "AirPrint Linux Auto",
                "-o", "printer-is-shared=true",
                "-o", "media=A4",
            ]
            if model and model != "raw":
                cmd += ["-m", model]
            rc, _, err = run_cmd(cmd, timeout=25)
            if rc != 0 and model != "raw":
                # Fallback to raw queue if selected PPD failed to load
                rc, _, err = run_cmd([
                    "lpadmin", "-p", name, "-E",
                    "-v", dev["uri"], "-D", label, "-L", "AirPrint Linux Auto",
                    "-o", "printer-is-shared=true",
                ], timeout=15)
                model = "raw"
            if rc == 0:
                run_cmd(["cupsenable", name], timeout=5)
                run_cmd(["cupsaccept", name], timeout=5)
                if not has_default:
                    run_cmd(["lpadmin", "-d", name], timeout=5)
                    has_default = True
                entry = {"name": name, "uri": dev["uri"], "model": model, "desc": desc}
                added.append(entry)
                print(f"[auto-pnp] Added {name} ({dev['uri']}) -> {model}", flush=True)
            else:
                print(f"[auto-pnp] Failed to add {dev['uri']}: {err.strip()}", file=sys.stderr, flush=True)

        return {"ok": True, "added": added, "found_usb": len(usb_devices)}
    finally:
        try:
            fcntl.flock(lock_fd.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
        lock_fd.close()


def main() -> None:
    ap = argparse.ArgumentParser(description="Auto-register USB printers into CUPS + AirPrint")
    ap.add_argument("--delay", type=float, default=0.0, help="Seconds to wait before scanning")
    ap.add_argument("--force", action="store_true", help="Run even if AIRPRINT_AUTO_ADD=0")
    ap.add_argument("--json", action="store_true", help="Output JSON summary")
    args = ap.parse_args()
    res = auto_add_all(delay=args.delay, force=args.force)
    if args.json:
        print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
