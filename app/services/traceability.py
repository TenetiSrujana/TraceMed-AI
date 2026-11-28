"""
Traceability matrix: every requirement -> its test case(s) -> status.

Medical device regulators (FDA, CDSCO, IEC 62304) expect this table
in an audit. Teams usually build it by hand in Excel.
"""

import csv
import io
import re

from app.database.models import GeneratedTestCase, RequirementReview, Section
from app.services.vagueness import find_vague_terms
from app.services.risk import risk_priority


def requirement_id(title: str, section_id: int) -> str:
    """'4.3 Alarm Thresholds' -> 'REQ-4.3'"""

    match = re.match(r"^(\d+(?:\.\d+)*)", title or "")
    return f"REQ-{match.group(1)}" if match else f"REQ-S{section_id}"


def parse_testcase_id(text: str, fallback: int) -> str:
    """Read the ID Gemini wrote under '## Test Case ID', else TC-<db id>."""

    match = re.search(r"Test Case ID\s*\n+\s*([^\n#]+)", text or "")
    return match.group(1).strip().strip("*") if match else f"TC-{fallback}"


def build_matrix(db, document_id: int):
    sections = (
        db.query(Section)
        .filter(Section.document_id == document_id)
        .order_by(Section.id)
        .all()
    )

    rows = []

    for sec in sections:
        if not sec.content.strip():
            continue

        tests = (
            db.query(GeneratedTestCase)
            .filter(GeneratedTestCase.section_id == sec.id)
            .all()
        )
        review = (
            db.query(RequirementReview)
            .filter(RequirementReview.section_id == sec.id)
            .order_by(RequirementReview.id.desc())
            .first()
        )

        valid = [t for t in tests if not t.stale]

        if valid:
            status = "Covered"
        elif tests:
            status = "Outdated"
        else:
            status = "Not covered"

        vague = [v["term"] for v in find_vague_terms(sec.content)]

        if review and not review.testable:
            quality = "Not testable"
        elif vague:
            quality = "Vague wording"
        else:
            quality = "OK"

        rows.append({
            "section_id": sec.id,
            "requirement_id": requirement_id(sec.title, sec.id),
            "title": sec.title,
            "page": sec.page,
            "risk": risk_priority(sec.title, sec.content)["level"],
            "quality": quality,
            "vague_words": ", ".join(vague),
            "test_cases": ", ".join(parse_testcase_id(t.test_case, t.id) for t in valid),
            "status": status,
        })

    total = len(rows)
    covered = sum(r["status"] == "Covered" for r in rows)
    high = [r for r in rows if r["risk"] == "High"]

    return {
        "rows": rows,
        "high_risk_total": len(high),
        "high_risk_covered": sum(r["status"] == "Covered" for r in high),
        "total": total,
        "covered": covered,
        "coverage_percent": round(100 * covered / total) if total else 0,
    }


def matrix_to_csv(rows) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow([
        "Requirement ID", "Title", "Page", "Risk", "Quality",
        "Vague words", "Test case IDs", "Status",
    ])
    for r in rows:
        writer.writerow([
            r["requirement_id"], r["title"], r["page"], r["risk"], r["quality"],
            r["vague_words"], r["test_cases"], r["status"],
        ])
    return out.getvalue()
