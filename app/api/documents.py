import json

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.database.database import SessionLocal
from app.database.models import (
    Document,
    Section,
    GeneratedTestCase,
    RequirementReview,
)
from app.services.vagueness import find_vague_terms
from app.services.risk import risk_priority
from app.services.traceability import build_matrix, matrix_to_csv

router = APIRouter()


@router.get("/documents")
def list_documents():
    """All uploaded documents, newest first."""

    db = SessionLocal()

    try:
        docs = db.query(Document).order_by(Document.id).all()

        # Documents with the same title are versions: v1, v2, ...
        seen = {}
        result = []
        for d in docs:
            seen[d.title] = seen.get(d.title, 0) + 1
            result.append({
                "id": d.id,
                "title": d.title,
                "version": f"v{seen[d.title]}",
                "sections": len(d.sections),
            })

        return list(reversed(result))

    finally:
        db.close()


@router.get("/documents/{document_id}/sections")
def get_sections(document_id: int):
    """Sections of one document, each with its generated test cases."""

    db = SessionLocal()

    try:
        if not db.get(Document, document_id):
            raise HTTPException(status_code=404, detail="Document not found")

        sections = (
            db.query(Section)
            .filter(Section.document_id == document_id)
            .order_by(Section.id)
            .all()
        )

        result = []

        for sec in sections:
            testcases = (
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

            result.append({
                "id": sec.id,
                "title": sec.title,
                "level": sec.level,
                "page": sec.page,
                "content": sec.content,
                "testcases": [
                    {"id": tc.id, "text": tc.test_case, "stale": tc.stale}
                    for tc in testcases
                ],
                # Free rule checks, computed on the fly
                "vague_terms": find_vague_terms(sec.content),
                "risk": risk_priority(sec.title, sec.content),
                # AI review, if one has been run
                "review": review and {
                    "testable": review.testable,
                    "problems": json.loads(review.problems or "[]"),
                    "suggested_rewrite": review.suggested_rewrite,
                },
            })

        return result

    finally:
        db.close()


@router.get("/documents/{document_id}/traceability")
def get_traceability(document_id: int):
    """Requirement -> test case -> status table, with coverage %."""

    db = SessionLocal()

    try:
        if not db.get(Document, document_id):
            raise HTTPException(status_code=404, detail="Document not found")

        return build_matrix(db, document_id)

    finally:
        db.close()


@router.get("/documents/{document_id}/traceability.csv")
def download_traceability(document_id: int):
    """Same table as a CSV file that opens in Excel, ready for an audit."""

    db = SessionLocal()

    try:
        if not db.get(Document, document_id):
            raise HTTPException(status_code=404, detail="Document not found")

        csv_text = matrix_to_csv(build_matrix(db, document_id)["rows"])

        return Response(
            content=csv_text,
            media_type="text/csv",
            headers={
                "Content-Disposition":
                    f'attachment; filename="traceability_doc{document_id}.csv"'
            },
        )

    finally:
        db.close()
