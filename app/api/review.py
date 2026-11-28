import json
import os
from typing import Optional

from fastapi import APIRouter, HTTPException

from app.database.database import SessionLocal
from app.database.models import Document, Section, RequirementReview
from app.services.llm import LLMService
from app.services.vagueness import find_vague_terms

router = APIRouter()


@router.post("/review/{document_id}")
def review_requirements(document_id: int, limit: Optional[int] = None):
    """
    Requirement quality check, in two steps:

    1. Free rule check on every section: find vague words.
    2. AI review only for flagged sections that have no review yet:
       Gemini explains the problem and suggests a testable rewrite.

    Running the cheap check first means we only pay for AI calls
    where they are needed.
    """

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

        requirements = [s for s in sections if s.content.strip()]

        # Step 1: free rule check
        flagged = []
        for sec in requirements:
            terms = find_vague_terms(sec.content)
            if terms:
                flagged.append((sec, terms))

        # Step 2: AI review for flagged sections not reviewed yet
        already_reviewed = {
            r.section_id
            for r in db.query(RequirementReview.section_id)
            .filter(RequirementReview.section_id.in_([s.id for s, _ in flagged]))
        }
        to_review = [(s, t) for s, t in flagged if s.id not in already_reviewed]

        max_sections = os.getenv("MAX_SECTIONS")
        if max_sections:
            limit = min(limit or int(max_sections), int(max_sections))
        if limit:
            to_review = to_review[:limit]

        reviewed = 0

        if to_review:
            llm = LLMService()

            for sec, terms in to_review:
                result = llm.review_requirement(
                    sec.title,
                    sec.content,
                    [t["term"] for t in terms],
                )

                if not result:
                    continue

                db.add(RequirementReview(
                    section_id=sec.id,
                    testable=bool(result.get("testable")),
                    problems=json.dumps(result.get("problems", [])),
                    suggested_rewrite=result.get("suggested_rewrite", ""),
                    llm_model=llm.model,
                ))
                db.commit()
                reviewed += 1

        return {
            "document_id": document_id,
            "requirements_checked": len(requirements),
            "flagged_by_rules": len(flagged),
            "ai_reviewed_now": reviewed,
            "waiting_for_ai_review": len(flagged) - len(already_reviewed) - reviewed,
        }

    finally:
        db.close()
