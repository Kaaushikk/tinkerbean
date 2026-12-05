import os
from pathlib import Path
import tempfile

# Tests never read or overwrite a real learner's database or connection metadata.
LOCAL = Path(__file__).resolve().parent.parent / ".local"
LOCAL.mkdir(exist_ok=True)
TEST_DIR = tempfile.TemporaryDirectory(prefix="tests-", dir=LOCAL, ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(TEST_DIR.name) / "progress.db").replace("\\", "/")
os.environ["TINKERBEAN_DATA_DIR"] = str(Path(TEST_DIR.name) / "connection")

import pytest
from fastapi.testclient import TestClient
from backend.database import Base, engine
from backend.main import app


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app, headers={"X-Tinkerbean": "1", "Origin": "http://127.0.0.1:8741"}) as value:
        yield value
