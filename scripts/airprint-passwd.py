#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""CLI utility to inspect, set, enable, or disable AirPrint-Linux-Server Web UI login password.

Usage:
  sudo airprint-passwd show                 # View login status and recovery code
  sudo airprint-passwd set                  # Set/reset password and enable login protection
  sudo airprint-passwd user <username>      # Change login username (default: admin)
  sudo airprint-passwd enable               # Enable login protection (requires password set)
  sudo airprint-passwd disable              # Disable login protection (unlock Web UI)
  sudo airprint-passwd regen-code           # Generate a new recovery code
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import hmac
import json
import os
import secrets
import sys
import tempfile
import time
from pathlib import Path

AUTH_FILE = Path(os.environ.get("AIRPRINT_AUTH_FILE", "/etc/airprint-linux/auth.json"))
PBKDF2_ITERS = 120_000


def hash_password(password: str, salt_hex: str | None = None) -> str:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERS)
    return f"pbkdf2_sha256${PBKDF2_ITERS}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, iters_s, salt_hex, expected_hex = stored_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iters_s))
        return hmac.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False


def generate_recovery_code() -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    parts = ["".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(3)]
    return "-".join(parts)


def load_auth() -> dict:
    default = {
        "enabled": False,
        "username": "admin",
        "password_hash": "",
        "recovery_code": "",
        "updated_at": "",
    }
    try:
        data = json.loads(AUTH_FILE.read_text("utf-8"))
        if (not isinstance(data, dict) or type(data.get("enabled")) is not bool
                or any(not isinstance(data.get(key, ""), str) for key in
                       ("username", "password_hash", "recovery_code", "updated_at"))):
            raise ValueError("Invalid authentication settings")
        default.update({key: data[key] for key in default.keys() & data.keys()})
    except FileNotFoundError:
        if AUTH_FILE.is_symlink():
            default["config_error"] = True
    except (OSError, ValueError):
        default["config_error"] = True
    return default


def save_auth(data: dict) -> None:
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
        os.replace(tmp, AUTH_FILE)
    finally:
        Path(tmp).unlink(missing_ok=True)


def main() -> int:
    if AUTH_FILE == Path("/etc/airprint-linux/auth.json") and os.geteuid() != 0:
        print("Error: please run with sudo (e.g. sudo airprint-passwd show)", file=sys.stderr)
        return 1

    ap = argparse.ArgumentParser(
        prog="airprint-passwd",
        description="Manage AirPrint-Linux-Server Web UI login password & recovery",
    )
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("show", help="Show current login status and recovery code")
    p_set = sub.add_parser("set", help="Set/reset Web UI password and enable login protection")
    p_set.add_argument("password", nargs="?", help="New password (prompts if omitted)")
    p_user = sub.add_parser("user", help="Change login username")
    p_user.add_argument("username", help="New username")
    sub.add_parser("enable", help="Enable Web UI login protection")
    sub.add_parser("disable", help="Disable Web UI login protection")
    sub.add_parser("regen-code", help="Generate a new recovery code")

    args = ap.parse_args()
    cmd = args.cmd or "show"
    cfg = load_auth()
    if cfg.pop("config_error", False) and cmd != "set":
        print("Invalid authentication settings. Reset with sudo airprint-passwd set.", file=sys.stderr)
        return 1

    if cmd == "show":
        print("==================================================")
        print(" AirPrint-Linux-Server — Web UI Password Status")
        print("==================================================")
        print(f" Config file   : {AUTH_FILE}")
        print(f" Login enabled : {'YES (Protected)' if cfg['enabled'] else 'NO (Open LAN)'}")
        print(f" Password set  : {'YES' if cfg['password_hash'] else 'NO'}")
        print(f" Recovery code : {cfg['recovery_code'] if cfg['recovery_code'] else '(none)'}")
        if cfg["updated_at"]:
            print(f" Last updated  : {cfg['updated_at']}")
        print("==================================================")
        return 0

    if cmd == "set":
        pw = args.password
        if pw is None:
            pw = getpass.getpass("New password: ")
            if pw != getpass.getpass("Confirm password: "):
                print("Error: passwords do not match.", file=sys.stderr)
                return 1
        pw = pw.strip()
        if len(pw) < 4:
            print("Error: password must be at least 4 characters.", file=sys.stderr)
            return 1
        cfg["password_hash"] = hash_password(pw)
        if not cfg.get("recovery_code"):
            cfg["recovery_code"] = generate_recovery_code()
        cfg["enabled"] = True
        save_auth(cfg)
        print("OK: Password updated and Web UI login ENABLED.")
        print(f"Recovery code: {cfg['recovery_code']}")
        return 0

    if cmd == "user":
        u = (args.username or "").strip()
        if not u or len(u) > 32 or any(c.isspace() for c in u):
            print("Error: invalid username (1-32 non-space characters).", file=sys.stderr)
            return 1
        cfg["username"] = u
        save_auth(cfg)
        print(f"OK: Username updated to '{u}'.")
        return 0

    if cmd == "enable":
        if not cfg.get("password_hash"):
            print("Error: no password set yet. Run: sudo airprint-passwd set <new-password>", file=sys.stderr)
            return 1
        cfg["enabled"] = True
        save_auth(cfg)
        print("OK: Web UI login protection ENABLED.")
        return 0

    if cmd == "disable":
        cfg["enabled"] = False
        save_auth(cfg)
        print("OK: Web UI login protection DISABLED (Web UI is now open without password).")
        return 0

    if cmd == "regen-code":
        cfg["recovery_code"] = generate_recovery_code()
        save_auth(cfg)
        print(f"OK: New recovery code: {cfg['recovery_code']}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
