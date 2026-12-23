"""A single launcher for Tinkerbean's local services. No paid services are provisioned."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import time
from urllib.parse import quote
from urllib.request import urlopen
import webbrowser

ROOT = Path(__file__).resolve().parent.parent
LOCAL = ROOT / ".local"
FLAGS = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


def run(args, **kwargs):
    return subprocess.run([str(a) for a in args], cwd=ROOT, check=True, creationflags=FLAGS, **kwargs)


def healthy():
    try:
        with urlopen("http://127.0.0.1:8741/api/health", timeout=2) as response:
            return json.load(response).get("app") == "tinkerbean"
    except Exception:
        return False


def main():
    os.chdir(ROOT)
    LOCAL.mkdir(exist_ok=True)
    # Some Windows managed environments redirect TEMP to an inaccessible package folder.
    (LOCAL / "tmp").mkdir(exist_ok=True)
    os.environ["TEMP"] = str(LOCAL / "tmp")
    os.environ["TMP"] = str(LOCAL / "tmp")
    print("\n  tinkerbean.\n  Making a little room for you...\n", flush=True)
    if not shutil.which("node") or not shutil.which("docker"):
        raise RuntimeError("Tinkerbean needs Node.js and Docker Desktop. Install them, start Docker Desktop, and open this launcher again.")
    python = ROOT / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    if not python.exists():
        run([sys.executable, "-m", "venv", "--without-pip", ROOT / ".venv"])
    fingerprint = hashlib.sha256((ROOT / "requirements.txt").read_bytes()).hexdigest()
    stamp = LOCAL / "python-dependencies.sha256"
    if not stamp.exists() or stamp.read_text() != fingerprint:
        # pip's --python option can manage a virtual environment that doesn't yet have pip.
        run([sys.executable, "-m", "pip", "--python", python, "install", "-r", ROOT / "requirements.txt"])
        stamp.write_text(fingerprint)
    npm = shutil.which("npm.cmd" if sys.platform == "win32" else "npm")
    if not (ROOT / "node_modules").exists():
        run([npm, "ci"])
    if not (ROOT / "dist" / "index.html").exists() or "--rebuild" in sys.argv:
        run([npm, "run", "build"])
    if healthy():
        if "--no-browser" not in sys.argv:
            webbrowser.open("http://127.0.0.1:8741")
        return
    if not engine_ready():
        print("  Waking up Docker Desktop...", flush=True)
        try:
            subprocess.run(["docker", "desktop", "start", "--detach"], cwd=ROOT, creationflags=FLAGS, timeout=15, capture_output=True)
        except subprocess.TimeoutExpired:
            pass
        for _ in range(45):
            if engine_ready():
                break
            time.sleep(2)
        else:
            raise RuntimeError("Docker’s Linux engine isn’t responding. Open Docker Desktop, wait for Engine running, then try this launcher again. Your progress has not been changed.")
    config = LOCAL / "database.json"
    if not config.exists():
        config.write_text(json.dumps({"password": secrets.token_urlsafe(32)}), "utf-8")
    password = json.loads(config.read_text("utf-8"))["password"]
    env = os.environ.copy()
    env["TINKERBEAN_DB_PASSWORD"] = password
    env["DATABASE_URL"] = "postgresql+psycopg://tinkerbean:" + quote(password, safe="") + "@127.0.0.1:55432/tinkerbean"
    print("  Opening your progress database...", flush=True)
    run(["docker", "compose", "up", "-d", "--wait", "db"], env=env)
    image = subprocess.run(["docker", "image", "inspect", "python:3.12-alpine"], capture_output=True, creationflags=FLAGS)
    if image.returncode != 0:
        run(["docker", "pull", "python:3.12-alpine"])
    science_image = subprocess.run(["docker", "image", "inspect", "tinkerbean-science:1"], capture_output=True, creationflags=FLAGS)
    if science_image.returncode != 0:
        print("  Preparing NumPy, pandas, scikit-learn and PyTorch for science exercises...", flush=True)
        try:
            run(["docker", "build", "-t", "tinkerbean-science:1", "-f", "backend/Dockerfile.science", "backend"], env=env)
        except subprocess.CalledProcessError:
            print("  Science packages could not be prepared. Other lessons are available; restart to retry.", flush=True)
    run([python, "-m", "alembic", "upgrade", "head"], env=env)
    log = (LOCAL / "backend.log").open("a", encoding="utf-8")
    backend = subprocess.Popen([str(python), "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8741", "--no-access-log"],
        cwd=ROOT, env=env, stdout=log, stderr=log, creationflags=FLAGS)
    (LOCAL / "backend.pid").write_text(str(backend.pid))
    for _ in range(40):
        if backend.poll() is not None:
            raise RuntimeError("Tinkerbean stopped during startup. See .local/backend.log in this folder.")
        if healthy():
            if "--no-browser" not in sys.argv:
                webbrowser.open("http://127.0.0.1:8741")
            print("  Your garden is ready: http://127.0.0.1:8741\n  You can close this window.\n", flush=True)
            return
        time.sleep(.5)
    raise RuntimeError("Tinkerbean is taking longer than expected. See .local/backend.log.")


def engine_ready():
    try:
        return subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"], capture_output=True, timeout=4, creationflags=FLAGS).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, subprocess.CalledProcessError, OSError) as error:
        print("\n  Couldn't open the garden: " + str(error), flush=True)
        sys.exit(1)
