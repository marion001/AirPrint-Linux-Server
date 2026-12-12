#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""AirPrint Linux — Portable CUPS + Avahi AirPrint Web Console.

Zero external Python dependencies (standard library only). Works across any
Armbian, Raspberry Pi OS, Debian, or Ubuntu host (arm64, armhf, amd64).
"""
from __future__ import annotations

import glob
import json
import mimetypes
import os
import platform
import re
import shutil
import socket
import subprocess
import tempfile
import time
from email.parser import BytesParser
from email.policy import default as email_policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
VERSION_FILE = APP_DIR.parent / "VERSION"
VERSION = VERSION_FILE.read_text(encoding="utf-8").strip() if VERSION_FILE.exists() else "12/12/2026"

HOST = os.environ.get("AIRPRINT_HOST", "0.0.0.0")
PORT = int(os.environ.get("AIRPRINT_PORT", "8088"))
MAX_UPLOAD_BYTES = int(os.environ.get("AIRPRINT_MAX_UPLOAD_MB", "100")) * 1024 * 1024

RE_PRINTER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
RE_JOB_ID = re.compile(r"^[A-Za-z0-9._-]+-\d+$|^\d+$")
RE_RANGE = re.compile(r"^[0-9,\-\s]{1,64}$")
ALLOWED_MEDIA = {
    "A4", "A5", "A6", "B5", "Letter", "Legal", "Executive",
    "EnvDL", "EnvC5", "Env10", "EnvMonarch",
    "w288h432", "Custom.100x150mm", "Custom.100x100mm",
    "Custom.75x100mm", "Custom.80x200mm", "Custom.58x200mm",
}
ALLOWED_SIDES = {"one-sided", "two-sided-long-edge", "two-sided-short-edge"}
ALLOWED_NUP = {"1", "2", "4", "6", "9"}
ALLOWED_ORIENT = {"auto", "3", "4", "5", "6"}
ALLOWED_EXTS = {".pdf", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".txt", ".ps"}


def run_cmd(args: list[str], timeout: int = 15, input_bytes: bytes | None = None) -> tuple[int, str, str]:
    try:
        p = subprocess.run(
            args,
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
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
        "usb_devices": usb_devices,
    }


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
                        cur["reason"] = val
        if cur:
            printers.append(cur)

    # Fallback if lpstat -p returned empty but -v had entries
    known = {p["name"] for p in printers}
    for name, uri in uris.items():
        if name not in known:
            printers.append({
                "name": name,
                "state": "idle",
                "status_line": "idle",
                "default": name == default_name,
                "uri": uri,
                "description": name,
                "location": "",
                "reason": "",
                "shared": True,
            })

    # Attach live IPP URL and options summary
    ip = get_primary_ip()
    for p in printers:
        p["ipp_url"] = f"http://{ip}:631/printers/{p['name']}"
    return printers


def list_jobs() -> list[dict]:
    jobs: list[dict] = []
    for flag, st in (("-o", "active"), ("-W", "completed")):
        args = ["lpstat", "-W", "completed", "-o"] if flag == "-W" else ["lpstat", "-o"]
        rc, out, _ = run_cmd(args, timeout=5)
        if rc != 0:
            continue
        lines = [l.strip() for l in out.splitlines() if l.strip()]
        if st == "completed":
            lines = lines[-20:][::-1]
        for line in lines:
            parts = line.split(None, 3)
            if len(parts) < 3:
                continue
            job_id = parts[0]
            printer = job_id.rsplit("-", 1)[0] if "-" in job_id else ""
            jobs.append({
                "id": job_id,
                "printer": printer,
                "user": parts[1],
                "size": parts[2],
                "time": parts[3] if len(parts) > 3 else "",
                "state": st,
            })
    return jobs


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


def read_logs(lines: int = 120) -> str:
    rc, out, _ = run_cmd(
        ["journalctl", "-u", "airprint-webui", "-u", "cups", "-u", "avahi-daemon", "-u", "airprint-usb-gadget",
         "-n", str(min(300, max(20, lines))), "--no-pager"],
        timeout=6,
    )
    if rc == 0 and out.strip():
        return out
    return read_text("/var/log/cups/error_log")[-8192:] or "Chưa có nhật ký."


class AirPrintHandler(BaseHTTPRequestHandler):
    server_version = f"AirPrintLinux/{VERSION}"

    def log_message(self, fmt: str, *args) -> None:
        return  # Keep journal clean; errors are explicitly logged

    def send_json(self, data: dict | list, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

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

        if path == "/api/state":
            self.send_json({
                "system": get_system_info(),
                "printers": list_printers(),
                "jobs": list_jobs(),
            })
            return
        if path == "/api/discover":
            self.send_json({"devices": discover_devices()})
            return
        if path == "/api/drivers":
            q = (qs.get("q") or [""])[0]
            self.send_json({"drivers": search_drivers(q)})
            return
        if path == "/api/logs":
            n = int((qs.get("n") or ["120"])[0])
            self.send_json({"logs": read_logs(n)})
            return

        # Static assets
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (STATIC_DIR / rel).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            target = STATIC_DIR / "index.html"
        data = target.read_bytes()
        ctype, _ = mimetypes.guess_type(str(target))
        if not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith(("text/", "application/javascript")):
            ctype += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-cache" if target.name == "index.html" else "public, max-age=3600")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/print":
            self.handle_print()
            return

        try:
            body = self.read_json_body()
        except Exception:
            self.send_json({"error": "Dữ liệu JSON không hợp lệ"}, 400)
            return

        if path == "/api/printers/add":
            self.handle_add_printer(body)
        elif path == "/api/printers/action":
            self.handle_printer_action(body)
        elif path == "/api/jobs/cancel":
            self.handle_cancel_job(body)
        elif path == "/api/system/action":
            self.handle_system_action(body)
        else:
            self.send_json({"error": "Endpoint không tồn tại"}, 404)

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
        self.send_json({"ok": True, "name": name, "message": f"Đã thêm máy in {name} và chia sẻ AirPrint"})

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
        elif action == "test":
            test_pdf = "/usr/share/cups/data/testprint"
            if Path(test_pdf).exists():
                rc, _, err = run_cmd(["lp", "-d", name, "-t", "AirPrint Test Page", test_pdf], timeout=15)
            else:
                txt = (
                    f"=== AIRPRINT LINUX TEST PAGE ===\n"
                    f"Printer : {name}\n"
                    f"Host    : {socket.gethostname()} ({get_primary_ip()})\n"
                    f"Version : {VERSION}\n"
                    f"Time    : {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                    f"Status  : OK\n"
                ).encode("utf-8")
                rc, _, err = run_cmd(["lp", "-d", name, "-t", "AirPrint Test Page"], timeout=15, input_bytes=txt)
        else:
            self.send_json({"error": "Hành động không hợp lệ"}, 400)
            return

        if rc != 0:
            self.send_json({"error": err.strip() or f"Thao tác {action} thất bại"}, 500)
            return
        self.send_json({"ok": True})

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

    def handle_system_action(self, body: dict) -> None:
        action = str(body.get("action") or "").strip()
        if action == "restart_cups":
            rc, _, err = run_cmd(["systemctl", "restart", "cups", "avahi-daemon"], timeout=20)
        elif action == "gadget_start":
            rc, _, err = run_cmd(["systemctl", "start", "airprint-usb-gadget"], timeout=15)
        elif action == "gadget_stop":
            rc, _, err = run_cmd(["systemctl", "stop", "airprint-usb-gadget"], timeout=15)
        else:
            self.send_json({"error": "Hành động hệ thống không hợp lệ"}, 400)
            return
        if rc != 0:
            self.send_json({"error": err.strip() or f"Lệnh {action} thất bại"}, 500)
            return
        self.send_json({"ok": True})


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), AirPrintHandler)
    print(f"AirPrint Linux {VERSION} listening on http://{HOST}:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
