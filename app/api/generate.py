import os
import traceback
from typing import Optional

from fastapi import APIRouter, HTTPException

from app.database.database import SessionLocal
from app.database.models import Document, Section, GeneratedTestCase
from app.database.storage import DatabaseManager
from app.services.llm import LLMService
from app.services.risk import risk_priority

router = APIRouter()


@router.post("/generate/{document_id}")
def generate_testcases(
    document_id: int,
    limit: Optional[int] = None,
    section_id: Optional[int] = None,
):
    """
    Generate test cases with Gemini.

    - section_id: generate for one section only.
    - Sections that already have an up-to-date (not stale) test case
      are skipped, so we never pay twice for the same requirement.
    - limit / MAX_SECTIONS cap how many AI calls one request makes.
    """

    db = SessionLocal()

    try:
        if not db.get(Document, document_id):
            raise HTTPException(status_code=404, detail="Document not found")

        query = db.query(Section).filter(Section.document_id == document_id)
        if section_id:
            query = query.filter(Section.id == section_id)
        sections = query.order_by(Section.id).all()

        # Sections that already have a valid test case
        covered = {
            row.section_id
            for row in db.query(GeneratedTestCase.section_id).filter(
                GeneratedTestCase.stale == False,  # noqa: E712
                GeneratedTestCase.section_id.in_([s.id for s in sections]),
            )
        }

        # Only requirements with text and no valid test case yet
        sections_to_process = [
            s for s in sections
            if s.content.strip() and s.id not in covered
        ]

        # Safety-critical requirements first (risk-based testing)
        order = {"High": 0, "Medium": 1, "Low": 2}
        sections_to_process.sort(
            key=lambda s: order[risk_priority(s.title, s.content)["level"]]
        )

        # On the public demo, MAX_SECTIONS caps each request so visitors
        # cannot use up the Gemini quota.
        max_sections = os.getenv("MAX_SECTIONS")
        if max_sections:
            limit = min(limit or int(max_sections), int(max_sections))

        if limit:
            sections_to_process = sections_to_process[:limit]

        generated = 0

        if sections_to_process:
            llm = LLMService()
            manager = DatabaseManager()

            for section in sections_to_process:
                try:
                    testcase = llm.generate_testcases(
                        section.title,
                        section.content,
                    )

                    if testcase:
                        manager.save_testcase(section.id, testcase, llm.model)
                        generated += 1

                except Exception as e:
                    print(f"Error generating test case for section {section.id}: {e}")
                    traceback.print_exc()

        return {
            "document_id": document_id,
            "sections_processed": len(sections_to_process),
            "testcases_generated": generated,
            "skipped_already_covered": len(covered),
            "status": "Completed",
        }

    finally:
        db.close()
