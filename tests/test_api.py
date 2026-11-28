import os

from tests.conftest import FakeLLM, V1


def test_upload_rejects_non_pdf(client):
    res = client.post("/upload", files={"file": ("notes.txt", b"hello")})
    assert res.status_code == 400


def test_upload_blocks_path_traversal(client):
    with open(V1, "rb") as f:
        res = client.post("/upload", files={"file": ("../../evil.pdf", f)})
    assert res.status_code == 200
    assert not os.path.exists("../evil.pdf")
    assert res.json()["filename"] == "upload_evil.pdf"


def test_demo_loads_two_versions_only_once(client):
    client.post("/demo")
    client.post("/demo")                 # clicking twice must not duplicate
    docs = client.get("/documents").json()
    assert sorted(d["version"] for d in docs) == ["v1", "v2"]


def test_generate_skips_sections_already_covered(client):
    client.post("/demo")
    first = client.post("/generate/1?limit=2").json()
    assert first["testcases_generated"] == 2

    # Same 2 sections are covered now, so the next call picks new ones
    second = client.post("/generate/1?limit=2").json()
    assert second["skipped_already_covered"] == 2
    assert FakeLLM.calls == 4


def test_generate_one_section(client):
    client.post("/demo")
    section = next(s for s in client.get("/documents/1/sections").json() if s["content"])
    res = client.post(f"/generate/1?section_id={section['id']}").json()
    assert res["testcases_generated"] == 1


def test_compare_marks_changed_tests_stale(client):
    client.post("/demo")
    client.post("/generate/1")          # test cases for every v1 requirement

    report = client.post("/compare/1/2").json()

    assert report["added"] == ["5.3 Data Export"]
    assert len(report["modified"]) == 4
    assert report["testcases_marked_stale"] == 4
    assert report["changes"][0]["diff"]       # word-level change report

    # v2 gets the tests: valid ones for unchanged rules, outdated for changed
    v2 = client.get("/documents/2/traceability").json()["rows"]
    statuses = [r["status"] for r in v2]
    assert statuses.count("Outdated") == 4
    assert statuses.count("Not covered") == 1      # the new 5.3 Data Export
    assert statuses.count("Covered") == len(v2) - 5

    # Comparing again must not duplicate test cases
    assert client.post("/compare/1/2").json()["testcases_carried_over"] == 0


def test_review_only_calls_ai_for_flagged_sections(client):
    client.post("/demo")
    res = client.post("/review/1").json()
    assert res["ai_reviewed_now"] == res["flagged_by_rules"]
    assert FakeLLM.calls == res["flagged_by_rules"] < res["requirements_checked"]


def test_traceability_matrix_and_csv(client):
    client.post("/demo")
    client.post("/generate/1?limit=5")

    matrix = client.get("/documents/1/traceability").json()
    assert matrix["covered"] == 5
    assert matrix["coverage_percent"] == round(100 * 5 / matrix["total"])

    csv_res = client.get("/documents/1/traceability.csv")
    assert csv_res.headers["content-type"].startswith("text/csv")
    assert csv_res.text.startswith("Requirement ID,Title,Page,Risk")
    assert matrix["high_risk_total"] > 0


def test_unknown_document_returns_404(client):
    assert client.post("/compare/1/99").status_code == 404
    assert client.get("/documents/99/traceability").status_code == 404
