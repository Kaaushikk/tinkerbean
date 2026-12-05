"""Isolated browser-test service. This does not touch the learner's progress."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
LOCAL = ROOT / ".local"
LOCAL.mkdir(exist_ok=True)
os.environ["DATABASE_URL"] = "sqlite:///" + str(LOCAL / "ui-tests.db").replace("\\", "/")
os.environ["TINKERBEAN_DATA_DIR"] = str(LOCAL / "ui-test-connection")

from backend.database import Base, engine

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8750, access_log=False)
