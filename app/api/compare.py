from fastapi import APIRouter, HTTPException

from app.database.database import SessionLocal
from app.database.models import Document, Section, GeneratedTestCase
from app.services.versioning import VersionComparator
from app.services.staleness import StalenessDetector
from app.services.diff import word_diff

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

        # Carry test cases over to the new version:
        # unchanged requirement -> test is still valid,
        # changed requirement   -> test is copied but marked outdated.
        old_by_id = {s.semantic_id: s for s in old_sections}
        pairs = [(old_by_id[s.semantic_id], s, False) for s in result["unchanged"]]
        pairs += [(old, new, True) for old, new in result["modified"]]
        carried = carry_over_testcases(db, pairs)

        return {
            "old_document_id": old_document_id,
            "new_document_id": new_document_id,
            "added": [s.title for s in result["added"]],
            "deleted": [s.title for s in result["deleted"]],
            "modified": [new.title for _, new in result["modified"]],
            # Word-by-word change report for every modified requirement
            "changes": [
                {
                    "title": new.title,
                    "page": new.page,
                    "diff": word_diff(old.content, new.content),
                }
                for old, new in result["modified"]
            ],
            "unchanged_count": len(result["unchanged"]),
            "testcases_marked_stale": stale_count,
            "testcases_carried_over": carried,
            # Only these new-version sections need fresh test cases
            "sections_needing_testcases": [
                s.id for s in result["added"]
            ] + [new.id for _, new in result["modified"]],
        }

    finally:
        db.close()


def carry_over_testcases(db, pairs):
    """
    Copy test cases from old sections to their matching new sections.
    Skips new sections that already have test cases, so comparing
    twice does not create duplicates.
    """

    copied = 0

    for old, new, outdated in pairs:
        has_tests = (
            db.query(GeneratedTestCase)
            .filter(GeneratedTestCase.section_id == new.id)
            .first()
        )
        if has_tests:
            continue

        tests = (
            db.query(GeneratedTestCase)
            .filter(GeneratedTestCase.section_id == old.id)
            .all()
        )

        for tc in tests:
            db.add(GeneratedTestCase(
                section_id=new.id,
                test_case=tc.test_case,
                llm_model=tc.llm_model,
                stale=outdated or tc.stale,
            ))
            copied += 1

    db.commit()
    return copied
