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
import ctypes
import json
import os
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


def exchange_installations(active: Path, staged: Path) -> None:
    """Atomically exchange two directories on the same Linux filesystem."""
    rename = ctypes.CDLL(None, use_errno=True).renameat2
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    if rename(-100, os.fsencode(active), -100, os.fsencode(staged), 2) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), str(active))


def apply_update(force: bool = False, restart: bool = True) -> dict:
    import fcntl

    active = INSTALL_DIR.absolute()
    try:
        active.parent.mkdir(parents=True, exist_ok=True)
        with (active.parent / f".{active.name}.update.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return {"ok": False, "updated": False, "error": "Another update is already running"}
            return apply_update_locked(active, force, restart)
    except OSError as exc:
        return {"ok": False, "updated": False, "error": str(exc)}


def apply_update_locked(active: Path, force: bool, restart: bool) -> dict:
    info = check_update()
    if not info.get("ok"):
        return info
    if not force and not info.get("update_available"):
        return {**info, "updated": False, "message": "Already up to date"}

    tmp = Path(tempfile.mkdtemp(prefix=f".{active.name}-update-", dir=active.parent))
    staged = tmp / "install"
    activated = False
    try:
        tar_path = tmp / "release.tar.gz"
        tar_path.write_bytes(http_get_bytes(info["tarball"], timeout=60))
        with tarfile.open(tar_path, "r:gz") as tf:
            members = tf.getmembers()
            for member in members:
                path = Path(member.name)
                if path.is_absolute() or ".." in path.parts or not (member.isdir() or member.isfile()):
                    raise RuntimeError(f"Unsupported archive member: {member.name}")
            tf.extractall(tmp / "src", members=members)

        roots = list((tmp / "src").iterdir())
        if len(roots) != 1 or not roots[0].is_dir():
            raise RuntimeError("Invalid GitHub archive layout")
        src_root = roots[0]
        for name in ("app/airprint_server.py", "app/static/index.html",
                     "scripts/self-update.py", "VERSION"):
            if not (src_root / name).is_file():
                raise RuntimeError(f"Archive missing {name}")

        new_ver = (src_root / "VERSION").read_text(encoding="utf-8").strip()
        if not new_ver or new_ver != info["latest"]:
            raise RuntimeError("Archive VERSION does not match update metadata")

        # Prepare both trees and the version file before changing the live path.
        staged.mkdir(mode=active.stat().st_mode & 0o777 if active.exists() else 0o755)
        for subdir in ("app", "scripts"):
            shutil.copytree(src_root / subdir, staged / subdir)
        for name in ("VERSION", "version.json"):
            if (src_root / name).is_file():
                shutil.copy2(src_root / name, staged / name)
        if active.is_dir():
            known = {"app", "scripts", "VERSION", "version.json"}
            for item in active.iterdir():
                if item.name not in known:
                    target = staged / item.name
                    if item.is_dir() and not item.is_symlink():
                        shutil.copytree(item, target, symlinks=True)
                    else:
                        shutil.copy2(item, target, follow_symlinks=False)

        for pyf in [*staged.glob("app/*.py"), *staged.glob("scripts/*.py")]:
            compile(pyf.read_bytes(), str(pyf), "exec")
            pyf.chmod(0o755)
        for script in staged.glob("scripts/*.sh"):
            script.chmod(0o755)

        backup = None
        if active.exists():
            exchange_installations(active, staged)
            activated = True
            backup = staged
        else:
            staged.rename(active)
            activated = True

        warnings = []
        if backup:
            previous = active.with_name(f"{active.name}.previous")
            try:
                if previous.exists():
                    shutil.rmtree(previous)
                staged.rename(previous)
                backup = previous
            except OSError as exc:
                warnings.append(f"Previous installation retained at {staged}: {exc}")

        udev_src = src_root / "udev" / "99-airprint-usb-autopnp.rules"
        udev_dir = Path("/etc/udev/rules.d")
        if udev_src.is_file() and udev_dir.is_dir():
            try:
                with tempfile.NamedTemporaryFile(dir=udev_dir, delete=False) as f:
                    rules_tmp = Path(f.name)
                    f.write(udev_src.read_bytes())
                try:
                    rules_tmp.chmod(0o644)
                    rules_tmp.replace(udev_dir / udev_src.name)
                finally:
                    rules_tmp.unlink(missing_ok=True)
                subprocess.run(["udevadm", "control", "--reload-rules"], check=True, timeout=10)
            except (OSError, subprocess.SubprocessError) as exc:
                warnings.append(f"Could not refresh USB rules: {exc}")

        message = f"Updated AirPrint-Linux-Server to {new_ver}."
        if restart and Path("/run/systemd/system").is_dir():
            # If Canon CAPT driver is installed, schedule background captdriver/CUPS USB patch refresh
            capt_script = active / "scripts" / "install-captdriver.sh"
            if capt_script.is_file() and Path("/usr/lib/cups/filter/rastertocapt").is_file():
                try:
                    subprocess.run(
                        ["systemd-run", "--on-active=5s", "--collect", "/bin/bash", str(capt_script)],
                        check=True, capture_output=True, timeout=10,
                    )
                    message += " CAPT driver & CUPS USB patch check scheduled."
                except (OSError, subprocess.SubprocessError) as exc:
                    warnings.append(f"Could not schedule CAPT driver refresh: {exc}")
            try:
                subprocess.run(
                    ["systemd-run", "--on-active=2s", "--collect", "systemctl", "restart", "airprint-webui"],
                    check=True, capture_output=True, timeout=10,
                )
                message += " Web UI restart scheduled."
            except (OSError, subprocess.SubprocessError) as exc:
                warnings.append(f"Could not schedule Web UI restart: {exc}")
        elif restart:
            message += " Restart the Web UI to load the update."
        if warnings:
            message += " " + " ".join(warnings)

        return {
            "ok": True,
            "updated": True,
            "previous": info["current"],
            "current": new_ver,
            "latest": new_ver,
            "update_available": False,
            "notes": info.get("notes", ""),
            "backup": str(backup) if backup else "",
            "message": message,
        }
    except Exception as exc:
        return {
            "ok": False,
            "updated": activated,
            "current": local_version(),
            "latest": info.get("latest", ""),
            "error": str(exc),
        }
    finally:
        # After an exchange, staged contains the previous live installation.
        if not activated or not staged.exists():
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
