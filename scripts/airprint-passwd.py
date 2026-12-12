#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""CLI utility to inspect, set, enable, or disable AirPrint-Linux-Server Web UI login password.

Usage:
  sudo airprint-passwd show                 # View current username, password & recovery code
  sudo airprint-passwd set <new-password>   # Set/reset password and enable login protection
  sudo airprint-passwd user <username>      # Change login username (default: admin)
  sudo airprint-passwd enable               # Enable login protection (requires password set)
  sudo airprint-passwd disable              # Disable login protection (unlock Web UI)
  sudo airprint-passwd regen-code           # Generate a new recovery code
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import secrets
import sys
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
        "password_plain": "",
        "recovery_code": "",
        "updated_at": "",
    }
    if not AUTH_FILE.is_file():
        return default
    try:
        data = json.loads(AUTH_FILE.read_text("utf-8"))
        if isinstance(data, dict):
            default.update(data)
    except Exception:
        pass
    return default


def save_auth(data: dict) -> None:
    AUTH_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(AUTH_FILE.parent, 0o700)
    except OSError:
        pass
    data["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    tmp = AUTH_FILE.with_suffix(".tmp")
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.chmod(str(tmp), 0o600)
    os.replace(str(tmp), str(AUTH_FILE))
    os.chmod(str(AUTH_FILE), 0o600)


def main() -> int:
    if os.geteuid() != 0 and AUTH_FILE == Path("/etc/airprint-linux/auth.json"):
        print("Error: please run with sudo (e.g. sudo airprint-passwd show)", file=sys.stderr)
        return 1

    ap = argparse.ArgumentParser(
        prog="airprint-passwd",
        description="Manage AirPrint-Linux-Server Web UI login password & recovery",
    )
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("show", help="Show current login status, username, password, and recovery code")
    p_set = sub.add_parser("set", help="Set/reset Web UI password and enable login protection")
    p_set.add_argument("password", help="New password (minimum 4 characters)")
    p_user = sub.add_parser("user", help="Change login username")
    p_user.add_argument("username", help="New username")
    sub.add_parser("enable", help="Enable Web UI login protection")
    sub.add_parser("disable", help="Disable Web UI login protection")
    sub.add_parser("regen-code", help="Generate a new recovery code")

    args = ap.parse_args()
    cmd = args.cmd or "show"
    cfg = load_auth()

    if cmd == "show":
        print("==================================================")
        print(" AirPrint-Linux-Server — Web UI Password Status")
        print("==================================================")
        print(f" Config file   : {AUTH_FILE}")
        print(f" Login enabled : {'YES (Protected)' if cfg['enabled'] else 'NO (Open LAN)'}")
        print(f" Password      : {cfg['password_plain'] if cfg['password_plain'] else '(not set yet)'}")
        print(f" Recovery code : {cfg['recovery_code'] if cfg['recovery_code'] else '(none)'}")
        if cfg["updated_at"]:
            print(f" Last updated  : {cfg['updated_at']}")
        print("==================================================")
        return 0

    if cmd == "set":
        pw = (args.password or "").strip()
        if len(pw) < 4:
            print("Error: password must be at least 4 characters.", file=sys.stderr)
            return 1
        cfg["password_hash"] = hash_password(pw)
        cfg["password_plain"] = pw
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
