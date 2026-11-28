import os
import sys
import tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)  # sample PDFs live in data/

# Use a throwaway database so tests never touch tracemed.db
_db_dir = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_db_dir}/test.db"
os.environ.pop("MAX_SECTIONS", None)
os.environ.setdefault("GEMINI_API_KEY", "test-key")

V1 = "data/ct200_manual.pdf"
V2 = "data/ct200_manual_v2.pdf"


class FakeLLM:
    """Stands in for Gemini so tests are free, fast and repeatable."""

    model = "fake-model"
    calls = 0

    def generate_testcases(self, title, content):
        FakeLLM.calls += 1
        return f"## Test Case ID\nTC-{title.split()[0]}\n\n## Objective\nCheck {title}"

    def review_requirement(self, title, content, terms):
        FakeLLM.calls += 1
        return {"testable": False, "problems": ["vague"], "suggested_rewrite": "shall X"}


@pytest.fixture()
def client(monkeypatch):
    from fastapi.testclient import TestClient
    import app.api.generate as generate
    import app.api.review as review
    from app.database.database import Base, engine
    from app.main import app

    # Fresh empty tables for every test
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    monkeypatch.setattr(generate, "LLMService", FakeLLM)
    monkeypatch.setattr(review, "LLMService", FakeLLM)
    FakeLLM.calls = 0

    yield TestClient(app)

    for f in os.listdir("data"):
        if f.startswith("upload_"):
            os.remove(os.path.join("data", f))
