import json

from fastapi import APIRouter, HTTPException

from app.database.database import SessionLocal
from app.database.models import (
    Document,
    Section,
    GeneratedTestCase,
    RequirementReview,
)
from app.services.vagueness import find_vague_terms

router = APIRouter()


@router.get("/documents")
def list_documents():
    """All uploaded documents, newest first."""

    db = SessionLocal()

    try:
        docs = db.query(Document).order_by(Document.id.desc()).all()

        return [
            {"id": d.id, "title": d.title, "sections": len(d.sections)}
            for d in docs
        ]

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
                # Free rule check, computed on the fly
                "vague_terms": find_vague_terms(sec.content),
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
