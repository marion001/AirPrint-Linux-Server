#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""GitHub Self-Updater for AirPrint-Linux-Server.

Checks `version.json` on GitHub (default: marion001/AirPrint-Linux-Server@main),
compares DD/MM/YYYY[.rev] versions, downloads the release tarball, validates
Python syntax before applying, updates /opt/airprint-linux (preserving user
settings in /etc/default/airprint-linux and all CUPS queues), and restarts
airprint-webui cleanly.
"""
from __future__ import annotations

import argparse
import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
from pathlib import Path

INSTALL_DIR = Path(os.environ.get("AIRPRINT_INSTALL_DIR", "/opt/airprint-linux"))
ENV_FILE = Path("/etc/default/airprint-linux")
DEFAULT_VERSION_URL = "https://raw.githubusercontent.com/marion001/AirPrint-Linux-Server/main/version.json"
DEFAULT_TARBALL_URL = "https://github.com/marion001/AirPrint-Linux-Server/archive/refs/heads/main.tar.gz"


def read_env_value(key: str, default: str = "") -> str:
    if ENV_FILE.is_file():
        for line in ENV_FILE.read_text("utf-8", errors="ignore").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            if k.strip() == key:
                return v.strip().strip('"').strip("'")
    return os.environ.get(key, default).strip()


def parse_version(ver: str) -> tuple[int, int, int, int]:
    """Parse DD/MM/YYYY[.-rev] into sortable (YYYY, MM, DD, rev)."""
    m = re.match(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})(?:[.-](\d+))?\s*$", ver or "")
    if m:
        dd, mm, yyyy, rev = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4) or 0)
        return (yyyy, mm, dd, rev)
    nums = [int(x) for x in re.findall(r"\d+", ver or "")]
    while len(nums) < 4:
        nums.append(0)
    return tuple(nums[:4])  # type: ignore[return-value]


def local_version() -> str:
    for p in (INSTALL_DIR / "VERSION", Path(__file__).resolve().parent.parent / "VERSION"):
        if p.is_file():
            return p.read_text("utf-8", errors="ignore").strip()
    return "01/01/2026"


def http_get_bytes(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "AirPrint-Linux-Updater/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def check_update() -> dict:
    url = read_env_value("AIRPRINT_UPDATE_URL", DEFAULT_VERSION_URL) or DEFAULT_VERSION_URL
    cur = local_version()
    try:
        raw = http_get_bytes(url, timeout=15)
        info = json.loads(raw.decode("utf-8"))
        latest = str(info.get("version") or "").strip()
        tarball = str(info.get("tarball") or DEFAULT_TARBALL_URL).strip()
        notes = str(info.get("notes") or "").strip()
        available = bool(latest) and parse_version(latest) > parse_version(cur)
        return {
            "ok": True,
            "current": cur,
            "latest": latest or cur,
            "update_available": available,
            "tarball": tarball,
            "notes": notes,
            "source_url": url,
            "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
    except Exception as exc:
        return {
            "ok": False,
            "current": cur,
            "latest": "",
            "update_available": False,
            "tarball": DEFAULT_TARBALL_URL,
            "notes": "",
            "source_url": url,
            "error": str(exc),
            "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        }


def apply_update(force: bool = False, restart: bool = True) -> dict:
    info = check_update()
    if not info.get("ok"):
        return info
    if not force and not info.get("update_available"):
        return {**info, "updated": False, "message": "Already up to date"}

    tar_url = info.get("tarball") or DEFAULT_TARBALL_URL
    tmp = Path(tempfile.mkdtemp(prefix="airprint_upd_"))
    try:
        tar_path = tmp / "release.tar.gz"
        tar_path.write_bytes(http_get_bytes(tar_url, timeout=60))

        with tarfile.open(tar_path, "r:gz") as tf:
            # Guard against path traversal in tar members
            for member in tf.getmembers():
                if member.name.startswith("/") or ".." in Path(member.name).parts:
                    raise RuntimeError(f"Unsafe path in archive: {member.name}")
            tf.extractall(tmp / "src")

        roots = [p for p in (tmp / "src").iterdir() if p.is_dir()]
        if not roots:
            raise RuntimeError("Invalid GitHub archive layout")
        src_root = roots[0]

        srv_py = src_root / "app" / "airprint_server.py"
        if not srv_py.is_file() or not (src_root / "VERSION").is_file():
            raise RuntimeError("Archive missing app/airprint_server.py or VERSION")

        # Validate Python syntax BEFORE replacing live installation
        for pyf in list((src_root / "app").glob("*.py")) + list((src_root / "scripts").glob("*.py")):
            py_compile.compile(str(pyf), doraise=True)

        INSTALL_DIR.mkdir(parents=True, exist_ok=True)
        for sub in ("app", "scripts"):
            src_sub = src_root / sub
            if src_sub.is_dir():
                dst_sub = INSTALL_DIR / sub
                if dst_sub.exists():
                    shutil.rmtree(dst_sub)
                shutil.copytree(src_sub, dst_sub)

        shutil.copy2(src_root / "VERSION", INSTALL_DIR / "VERSION")
        if (src_root / "version.json").is_file():
            shutil.copy2(src_root / "version.json", INSTALL_DIR / "version.json")

        for exe in list((INSTALL_DIR / "app").glob("*.py")) + list((INSTALL_DIR / "scripts").glob("*.sh")) + list((INSTALL_DIR / "scripts").glob("*.py")):
            os.chmod(exe, 0o755)

        udev_src = src_root / "udev" / "99-airprint-usb-autopnp.rules"
        if udev_src.is_file() and Path("/etc/udev/rules.d").is_dir():
            shutil.copy2(udev_src, "/etc/udev/rules.d/99-airprint-usb-autopnp.rules")
            subprocess.run(["udevadm", "control", "--reload-rules"], check=False, timeout=10)

        new_ver = (INSTALL_DIR / "VERSION").read_text("utf-8", errors="ignore").strip()

        if restart and shutil.which("systemctl"):
            # Delayed restart so caller HTTP response completes cleanly
            subprocess.Popen(
                ["bash", "-c", "sleep 1.5 && systemctl restart airprint-webui"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )

        return {
            "ok": True,
            "updated": True,
            "previous": info["current"],
            "current": new_ver,
            "latest": new_ver,
            "update_available": False,
            "notes": info.get("notes", ""),
            "message": f"Updated AirPrint-Linux-Server to {new_ver}. Restarting Web UI...",
        }
    except Exception as exc:
        return {
            "ok": False,
            "updated": False,
            "current": info["current"],
            "latest": info.get("latest", ""),
            "error": str(exc),
        }
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="AirPrint-Linux-Server GitHub Updater")
    ap.add_argument("--check", action="store_true", help="Check GitHub version.json")
    ap.add_argument("--apply", action="store_true", help="Download and apply update from GitHub")
    ap.add_argument("--force", action="store_true", help="Re-apply even if version matches")
    ap.add_argument("--no-restart", action="store_true", help="Do not restart airprint-webui")
    args = ap.parse_args()

    if args.apply:
        res = apply_update(force=args.force, restart=not args.no_restart)
    else:
        res = check_update()
    print(json.dumps(res, ensure_ascii=False))
    sys.exit(0 if res.get("ok") else 1)


if __name__ == "__main__":
    main()
