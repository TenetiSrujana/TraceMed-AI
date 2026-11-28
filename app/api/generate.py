import os
from typing import Optional

from fastapi import APIRouter, HTTPException
import traceback

from app.database.database import SessionLocal
from app.database.models import Document, Section
from app.database.storage import DatabaseManager
from app.services.llm import LLMService

router = APIRouter()


@router.post("/generate/{document_id}")
def generate_testcases(document_id: int, limit: Optional[int] = None):

    db = SessionLocal()

    try:
        document = (
            db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        sections = (
            db.query(Section)
            .filter(Section.document_id == document_id)
            .all()
        )

        llm = LLMService()
        manager = DatabaseManager()

        generated = 0

        # Only sections with requirement text need test cases.
        # `limit` is optional (useful on the free Gemini quota).
        sections_to_process = [s for s in sections if s.content.strip()]

        # On the public demo, MAX_SECTIONS caps each request so visitors
        # cannot use up the Gemini quota.
        max_sections = os.getenv("MAX_SECTIONS")
        if max_sections:
            limit = min(limit or int(max_sections), int(max_sections))

        if limit:
            sections_to_process = sections_to_process[:limit]

        for section in sections_to_process:

            try:
                testcase = llm.generate_testcases(
                    section.title,
                    section.content
                )

                if testcase:

                    manager.save_testcase(
                        section.id,
                        testcase,
                        llm.model
                    )

                    generated += 1

            except Exception as e:

                print("\n" + "=" * 80)
                print(f"Error generating testcase for Section ID: {section.id}")
                print(f"Error: {e}")
                traceback.print_exc()
                print("=" * 80 + "\n")

        return {
            "document_id": document_id,
            "sections_processed": len(sections_to_process),
            "testcases_generated": generated,
            "status": "Completed"
        }

    finally:
        db.close()