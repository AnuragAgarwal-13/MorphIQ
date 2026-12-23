"""Run the adaptive IT operations workspace on local loopback interfaces."""
import argparse
import getpass
import hashlib
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener
import webbrowser
import warnings

SCRIPT = Path(__file__).resolve()
ROOT = SCRIPT.parent
if not (ROOT / "backend/app/core/config.py").is_file():
    ROOT = Path.cwd()
API = ROOT / "backend"
WEB = ROOT / "frontend"
VENV = API / ".venv"
ON_WINDOWS = os.name == "nt"
PY = VENV / ("Scripts/python.exe" if ON_WINDOWS else "bin/python")
VITE = WEB / "node_modules/vite/bin/vite.js"
URL = "http://127.0.0.1:5173"
HEALTH = "http://127.0.0.1:8001/health"


def check_connection():
    """Runs under backend/.venv with the same configuration as the migrations."""
    sys.path.insert(0, str(API))
    try:
        from app.core.config import settings
        from app.core.database import engine
        from sqlalchemy import text
    except (ValueError, TypeError, OSError):
        print("Check backend/.env. Use a numeric DB_PORT and UTF-8 encoding.")
        return 1
    if engine.dialect.name != "postgresql":
        print("Expected PostgreSQL. Check DB_MODE.")
        return 1
    print(f"PostgreSQL target: {settings.DB_USER}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}", flush=True)
    try:
        with engine.connect() as conn:
            db, user = conn.execute(text("SELECT current_database(), current_user")).one()
            print(f"Connected to {db} as {user}.")
            return 0
    except Exception as exc:
        err = getattr(exc, "orig", exc)
        msg = str(err).lower()
        code = getattr(err, "sqlstate", None)
        if code == "28P01" or "password authentication failed" in msg or "no password supplied" in msg:
            print("PostgreSQL needs a valid password. Check DB_USER and DB_PASSWORD in backend/.env.")
            if settings.DB_HOST.lower() in ("localhost", "127.0.0.1", "::1"):
                return 23
        elif code == "3D000" or ("database " in msg and "does not exist" in msg):
            print("Database not found. In pgAdmin run the statement in docs/create_database.sql once as an administrator.")
        elif "role " in msg and "does not exist" in msg:
            print("Unknown PostgreSQL role. Check DB_USER in backend/.env.")
        elif "pg_hba.conf" in msg:
            print("PostgreSQL rejected the connection under its access rules. Check the server log.")
        elif any(s in msg for s in ("refused", "10061", "timed out", "timeout expired", "unreachable")):
            print("Server unreachable. On Windows open services.msc, start the PostgreSQL service, "
                  "and verify DB_HOST and DB_PORT against pgAdmin.")
        elif "resolve" in msg or "translate host" in msg or "getaddrinfo" in msg:
            print("Cannot resolve DB_HOST. For a local server try DB_HOST=127.0.0.1.")
        else:
            print(f"Connection failed ({type(err).__name__}, SQLSTATE {code or 'unknown'}). "
                  "Check the PostgreSQL server log and backend/.env.")
        return 1
    finally:
        engine.dispose()


def verify_postgres(env):
    command = [str(PY), str(SCRIPT), "--internal-probe"]
    result = subprocess.run(command, cwd=ROOT, env=env).returncode
    if result == 23 and sys.stdin.isatty():
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            try:
                secret = getpass.getpass("PostgreSQL role password (hidden, this run only): ")
            except (EOFError, getpass.GetPassWarning):
                secret = ""
        if secret:
            env["DB_PASSWORD"] = secret
            result = subprocess.run(command, cwd=ROOT, env=env).returncode
    if result:
        raise RuntimeError("Connection check failed before migration. Check backend/.env or use --demo.")


def run(args, cwd, env):
    subprocess.run([str(a) for a in args], cwd=cwd, env=env, check=True)


def install_if_changed(marker, files, args, folder, env, force):
    stamp = hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()
    if not force and marker.is_file() and marker.read_text().strip() == stamp:
        return
    run(args, folder, env)
    marker.write_text(stamp, encoding="ascii")


def setup(env, force):
    if sys.version_info < (3, 11):
        raise RuntimeError("Use Python 3.11 or newer. Python 3.12 is recommended.")
    npm = shutil.which("npm.cmd" if ON_WINDOWS else "npm")
    node = shutil.which("node")
    if not npm or not node:
        raise RuntimeError("Install Node.js 22.13+ with npm and restart VS Code.")
    version = subprocess.check_output([node, "-p", "process.versions.node"], text=True)
    if tuple(map(int, version.strip().split(".")[:2])) < (22, 13):
        raise RuntimeError("Use Node.js 22.13 or newer. Node.js 24 is recommended.")
    print("Preparing the Python environment and frontend packages...", flush=True)
    if not PY.is_file() or subprocess.run([str(PY), "-m", "pip", "--version"],
                                         stdout=subprocess.DEVNULL).returncode:
        run([sys.executable, "-m", "venv", VENV], ROOT, env)
    install_if_changed(VENV / ".runtime-deps", [API / "requirements.txt"],
                       [PY, "-m", "pip", "install", "--disable-pip-version-check", "-r", "requirements.txt"],
                       API, env, force)
    install_if_changed(WEB / "node_modules/.morphiq-deps", [WEB / "package-lock.json", WEB / "package.json"],
                       [npm, "ci", "--include=dev", "--include=optional", "--no-fund", "--no-audit"],
                       WEB, env, force or not VITE.is_file())
    run([PY, "-c", "from app.ml.predictor import predict_intent; print('Intent model:', "
                   "predict_intent('Show IT operations overview')['model_version'])"], API, env)
    return node


def check_ports():
    for port in (8001, 5173):
        with socket.socket() as sock:
            if not ON_WINDOWS:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(("127.0.0.1", port))
            except OSError as exc:
                raise RuntimeError(f"Port {port} is unavailable. Stop any previous server using it first.") from exc


def wait_ready(url, processes):
    client = build_opener(ProxyHandler({}))
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        if any(p.poll() is not None for p in processes):
            raise RuntimeError("A server stopped during startup. See the error above.")
        try:
            with client.open(url, timeout=1) as response:
                if response.status == 200:
                    return
        except (URLError, OSError):
            time.sleep(0.35)
    raise RuntimeError("Timed out waiting for " + url)


def serve(node, env, launch_browser):
    processes = []
    try:
        processes.append(subprocess.Popen([str(PY), "-m", "uvicorn", "app.main:app",
                                           "--host", "127.0.0.1", "--port", "8001"], cwd=API, env=env))
        wait_ready(HEALTH, processes)
        web_env = {k: v for k, v in env.items() if k.upper() not in ("DB_PASSWORD", "PGPASSWORD")}
        processes.append(subprocess.Popen([node, str(VITE), "--host", "127.0.0.1", "--port", "5173",
                                           "--strictPort"], cwd=WEB, env=web_env))
        wait_ready(URL, processes)
        print(f"\nDashboard  {URL}\nAPI docs   http://127.0.0.1:8001/docs\nCtrl+C stops both servers.", flush=True)
        if launch_browser:
            webbrowser.open(URL)
        while all(p.poll() is None for p in processes):
            time.sleep(0.5)
        raise RuntimeError("One server stopped. See the output above.")
    finally:
        for proc in reversed(processes):
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def main():
    if not (API / "app/core/config.py").is_file() or not (WEB / "package-lock.json").is_file():
        raise RuntimeError("Run from the MorphIQ folder containing start.py, backend and frontend.")
    if sys.argv[1:] == ["--internal-probe"]:
        sys.exit(check_connection())
    parser = argparse.ArgumentParser(description="Set up and run the MorphIQ dashboard.")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--demo", action="store_true", help="Use the separate SQLite demo (default).")
    modes.add_argument("--postgres", action="store_true", help="Use PostgreSQL settings in backend/.env.")
    modes.add_argument("--check-db", action="store_true", help="Check PostgreSQL without changing tables or starting servers.")
    parser.add_argument("--seed", action="store_true", help="Accepted for compatibility. Empty databases are seeded automatically.")
    parser.add_argument("--install", action="store_true", help="Reinstall dependencies before startup.")
    parser.add_argument("--setup-only", action="store_true", help="Install and prepare the database, then exit.")
    parser.add_argument("--no-browser", action="store_true", help="Skip opening the dashboard tab.")
    args = parser.parse_args()
    if args.check_db:
        args.postgres = True
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    env["DB_MODE"] = "postgres" if args.postgres else "sqlite"
    # Keep inherited database names from redirecting this installation.
    env["DB_NAME"] = "morphiq_it"
    if not args.postgres:
        env["DB_PORT"] = "5432"
        env["SQLITE_FILE"] = str(API / ".morphiq" / "it-demo.sqlite3")
    elif not (API / ".env").is_file() and not env.get("DB_USER"):
        print("Using defaults: morphiq_user on localhost:5432/morphiq_it. Customize in backend/.env.")
    if not args.setup_only and not args.check_db:
        check_ports()
    print("Database mode:", env["DB_MODE"], flush=True)
    install_env = {k: v for k, v in env.items() if k.upper() not in ("DB_PASSWORD", "PGPASSWORD")}
    if not args.check_db or not PY.is_file() or not (VENV / ".runtime-deps").is_file() or args.install:
        node = setup(install_env, args.install)
    if args.postgres:
        verify_postgres(env)
    if args.check_db:
        return
    run([PY, "-m", "scripts.run_migration"], API, env)
    run([PY, "-m", "scripts.seed_database"], API, env)
    if not args.setup_only:
        serve(node, env, not args.no_browser)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        print(f"\nSetup or startup failed. {error}\nSee README.md for recovery steps.", file=sys.stderr)
        sys.exit(1)
