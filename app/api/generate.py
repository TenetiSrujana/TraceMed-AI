from fastapi import APIRouter, HTTPException
import traceback

from app.database.database import SessionLocal
from app.database.models import Document, Section
from app.database.storage import DatabaseManager
from app.services.llm import LLMService

router = APIRouter()


@router.post("/generate/{document_id}")
def generate_testcases(document_id: int):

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
        sections_to_process = sections[:3]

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
                        "gemini-2.5-flash"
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