#!/usr/bin/env python3
"""
AILeadGenSystem Watchdog
Checks all services every run, auto-heals local ones, alerts on cloud failures.
Run via: python scripts/watchdog.py
Scheduled via launchd: make monitor-start
Logs: logs/watchdog.log
"""
import os
import sys
import socket
import subprocess
import time
import json
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

PROJECT_DIR = Path(__file__).parent.parent.resolve()
LOG_FILE = PROJECT_DIR / "logs" / "watchdog.log"
MAX_LOG_LINES = 2000  # rotate after this many lines


def _load_env():
    env_file = PROJECT_DIR / ".env"
    if not env_file.exists():
        return
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            if k.strip() not in os.environ:
                os.environ[k.strip()] = v.strip().strip('"').strip("'")


def _log(level, msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] [{level:5s}] {msg}"
    print(line, flush=True)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")
    _rotate_log()


def _rotate_log():
    try:
        lines = LOG_FILE.read_text().splitlines()
        if len(lines) > MAX_LOG_LINES:
            LOG_FILE.write_text("\n".join(lines[-MAX_LOG_LINES:]) + "\n")
    except Exception:
        pass


def _notify(title, body):
    try:
        safe_body = body.replace('"', "'")[:200]
        subprocess.run(
            ["osascript", "-e",
             f'display notification "{safe_body}" with title "{title}" sound name "Funk"'],
            timeout=5, capture_output=True,
        )
    except Exception:
        pass


def _port_open(host, port, timeout=3):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False


def _http_get(url, timeout=8):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, str(e)
    except Exception as e:
        return None, str(e)


def _run(cmd, timeout=60):
    r = subprocess.run(
        cmd, shell=True, capture_output=True, text=True, timeout=timeout,
        cwd=str(PROJECT_DIR),
    )
    return r.returncode == 0, r.stdout.strip(), r.stderr.strip()


def _docker_compose_service_running(service):
    ok, out, _ = _run(
        f"docker compose ps --format json {service} 2>/dev/null"
    )
    if not out:
        return False
    try:
        data = [json.loads(l) for l in out.strip().splitlines() if l.strip()]
        return any(
            d.get("State", "").lower() in ("running", "up")
            for d in data
        )
    except Exception:
        return service.lower() in out.lower()


def check_postgres():
    if _port_open("localhost", 5432):
        return True, "UP"
    if _docker_compose_service_running("postgres"):
        return True, "UP (container up, port starting)"
    return False, "DOWN"


def check_redis():
    if _port_open("localhost", 6379):
        return True, "UP"
    if _docker_compose_service_running("redis"):
        return True, "UP (container up, port starting)"
    return False, "DOWN"


def check_local_api():
    status, body = _http_get("http://localhost:8000/health")
    if status == 200:
        try:
            data = json.loads(body)
            svc_status = data.get("status", "ok")
            checks = data.get("checks", {})
            degraded = [k for k, v in checks.items() if v != "ok"]
            if degraded:
                return False, f"DEGRADED — failing: {', '.join(degraded)}"
        except Exception:
            pass
        return True, "UP"
    return False, f"DOWN (http {status})"


def check_local_frontend():
    if not _port_open("localhost", 5173, timeout=2):
        return False, "DOWN (port 5173 not open)"
    status, _ = _http_get("http://localhost:5173", timeout=5)
    if status in (200, 304):
        return True, "UP"
    return False, f"DOWN (http {status})"


def heal_infra():
    """Restart postgres + redis via docker compose."""
    _log("WARN", "Restarting infra (postgres + redis)...")
    ok, out, err = _run("docker compose up postgres redis -d", timeout=90)
    if ok:
        time.sleep(5)
        return True
    _log("ERROR", f"docker compose up failed: {err}")
    return False


def heal_api():
    """Kill any hanging uvicorn, re-launch in background."""
    _run("pkill -f 'uvicorn api.main:app' || true", timeout=10)
    time.sleep(2)
    log_path = PROJECT_DIR / "logs" / "api.log"
    venv_python = PROJECT_DIR / ".venv" / "bin" / "python"
    venv_uvicorn = PROJECT_DIR / ".venv" / "bin" / "uvicorn"
    env = {
        **os.environ,
        "PYTHONPATH": str(PROJECT_DIR),
    }
    subprocess.Popen(
        [str(venv_uvicorn), "api.main:app",
         "--host", "0.0.0.0", "--port", "8000"],
        cwd=str(PROJECT_DIR),
        env=env,
        stdout=open(log_path, "a"),
        stderr=subprocess.STDOUT,
    )
    time.sleep(6)
    status, _ = _http_get("http://localhost:8000/health")
    return status == 200


def main():
    _load_env()
    LOG_FILE.parent.mkdir(exist_ok=True)

    _log("INFO", "=" * 60)
    _log("INFO", "Watchdog starting health sweep")

    issues = []
    healed = []

    # ── Postgres ────────────────────────────────────────────────
    pg_ok, pg_msg = check_postgres()
    _log("INFO" if pg_ok else "WARN", f"Postgres: {pg_msg}")
    if not pg_ok:
        if heal_infra():
            # re-check
            pg_ok, pg_msg = check_postgres()
            if pg_ok:
                healed.append("postgres")
                _log("INFO", "Postgres: HEALED")
            else:
                issues.append("Postgres still down after restart")
                _log("ERROR", "Postgres: STILL DOWN after restart")
        else:
            issues.append("Postgres down — docker compose failed")

    # ── Redis ────────────────────────────────────────────────────
    rd_ok, rd_msg = check_redis()
    _log("INFO" if rd_ok else "WARN", f"Redis:    {rd_msg}")
    if not rd_ok:
        if heal_infra():
            rd_ok, rd_msg = check_redis()
            if rd_ok:
                healed.append("redis")
                _log("INFO", "Redis: HEALED")
            else:
                issues.append("Redis still down after restart")
                _log("ERROR", "Redis: STILL DOWN after restart")
        else:
            issues.append("Redis down — docker compose failed")

    # ── Local API ────────────────────────────────────────────────
    api_ok, api_msg = check_local_api()
    _log("INFO" if api_ok else "WARN", f"Local API: {api_msg}")
    if not api_ok:
        _log("WARN", "Attempting API restart...")
        if heal_api():
            healed.append("api")
            _log("INFO", "API: HEALED")
        else:
            issues.append("API down — restart failed, check logs/api.log")
            _log("ERROR", "API: STILL DOWN after restart attempt")

    # ── Local Frontend (optional, dev only) ─────────────────────
    fe_ok, fe_msg = check_local_frontend()
    _log("INFO" if fe_ok else "WARN", f"Frontend: {fe_msg}")
    if not fe_ok:
        # Don't auto-restart frontend — dev server needs interactive context
        _log("WARN", "Frontend down. Run: cd frontend && npm run dev")
        issues.append("Frontend down — run: cd frontend && npm run dev")

    # ── Cloud API ────────────────────────────────────────────────
    cloud_api = os.environ.get("CLOUD_API_URL", "").rstrip("/")
    if cloud_api:
        status, body = _http_get(f"{cloud_api}/health", timeout=12)
        if status == 200:
            _log("INFO", f"Cloud API: UP ({cloud_api})")
        else:
            _log("ERROR", f"Cloud API: DOWN ({cloud_api}) — http {status}")
            issues.append(f"Cloud API DOWN: {cloud_api}")

    # ── Cloud Frontend ───────────────────────────────────────────
    cloud_fe = os.environ.get("CLOUD_FRONTEND_URL", "").rstrip("/")
    if cloud_fe:
        status, _ = _http_get(cloud_fe, timeout=12)
        if status in (200, 301, 302, 304):
            _log("INFO", f"Cloud Frontend: UP ({cloud_fe})")
        else:
            _log("ERROR", f"Cloud Frontend: DOWN ({cloud_fe}) — http {status}")
            issues.append(f"Cloud Frontend DOWN: {cloud_fe}")

    # ── Summary ──────────────────────────────────────────────────
    if issues:
        summary = " | ".join(issues)
        _log("ERROR", f"SUMMARY: {len(issues)} issue(s): {summary}")
        _notify("AILeadGen ALERT", summary)
        sys.exit(1)
    elif healed:
        msg = f"Auto-healed: {', '.join(healed)}"
        _log("INFO", f"SUMMARY: All services UP. {msg}")
        _notify("AILeadGen Watchdog", msg)
    else:
        _log("INFO", "SUMMARY: All services UP. No action needed.")

    sys.exit(0)


if __name__ == "__main__":
    main()
