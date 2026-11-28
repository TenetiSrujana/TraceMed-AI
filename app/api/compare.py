from fastapi import APIRouter, HTTPException

from app.database.database import SessionLocal
from app.database.models import Document, Section
from app.services.versioning import VersionComparator
from app.services.staleness import StalenessDetector

router = APIRouter()


@router.post("/compare/{old_document_id}/{new_document_id}")
def compare_versions(old_document_id: int, new_document_id: int):
    """
    Compare two uploaded versions of a document.

    - Sections are matched by semantic_id (stable across versions).
    - A different content_hash means the requirement text changed.
    - Test cases of modified or deleted sections are marked stale.
    """

    db = SessionLocal()

    try:
        for doc_id in (old_document_id, new_document_id):
            if not db.get(Document, doc_id):
                raise HTTPException(
                    status_code=404,
                    detail=f"Document {doc_id} not found"
                )

        old_sections = (
            db.query(Section)
            .filter(Section.document_id == old_document_id)
            .all()
        )
        new_sections = (
            db.query(Section)
            .filter(Section.document_id == new_document_id)
            .all()
        )

        result = VersionComparator().compare(old_sections, new_sections)

        # A deleted requirement makes its test cases outdated too,
        # so treat it like a modification when marking stale.
        outdated = result["modified"] + [
            (sec, None) for sec in result["deleted"]
        ]
        stale_count = StalenessDetector(db).mark_stale(outdated)

        return {
            "old_document_id": old_document_id,
            "new_document_id": new_document_id,
            "added": [s.title for s in result["added"]],
            "deleted": [s.title for s in result["deleted"]],
            "modified": [new.title for _, new in result["modified"]],
            "unchanged_count": len(result["unchanged"]),
            "testcases_marked_stale": stale_count,
            # Only these new-version sections need fresh test cases
            "sections_needing_testcases": [
                s.id for s in result["added"]
            ] + [new.id for _, new in result["modified"]],
        }

    finally:
        db.close()
