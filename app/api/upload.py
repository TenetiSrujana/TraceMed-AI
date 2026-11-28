import os
import shutil

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.database.database import SessionLocal
from app.database.models import Document
from app.parser.pdf_parser import PDFParser
from app.parser.hierarchy import HierarchyBuilder
from app.database.storage import DatabaseManager

router = APIRouter()

SAMPLE_FILES = ["data/ct200_manual.pdf", "data/ct200_manual_v2.pdf"]
SAMPLE_TITLE = "CardioTrack CT-200"


def ingest_pdf(file_path: str) -> dict:
    """PDF -> parse -> hierarchy tree -> save in the database."""

    try:
        nodes = PDFParser(file_path).parse()
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this PDF")

    builder = HierarchyBuilder()
    tree = builder.build(nodes)

    if builder.count_sections() == 0:
        raise HTTPException(
            status_code=400,
            detail="No section headings found. TraceMed needs numbered or bold headings.",
        )

    if not tree["document_title"]:
        tree["document_title"] = os.path.basename(file_path)

    document_id = DatabaseManager().save_document(tree)

    return {
        "document_id": document_id,
        "sections": builder.count_sections(),
        "filename": os.path.basename(file_path),
    }


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    os.makedirs("data", exist_ok=True)

    # Keep only the bare file name, so "../x" cannot write outside data/
    filename = os.path.basename(file.filename or "")

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file")

    # Prefix keeps uploads from overwriting the sample manuals
    file_path = os.path.join("data", "upload_" + filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = ingest_pdf(file_path)

    return {"message": "Document uploaded and parsed successfully", **result}


@router.post("/demo")
def load_demo():
    """
    Load the sample blood-pressure monitor manual (v1 and v2),
    so anyone can try the app without their own PDF.
    """

    # Already loaded? Return the existing copies instead of duplicating
    db = SessionLocal()
    try:
        existing = (
            db.query(Document)
            .filter(Document.title.like(f"{SAMPLE_TITLE}%"))
            .order_by(Document.id)
            .all()
        )
        if len(existing) >= len(SAMPLE_FILES):
            return [
                {"document_id": d.id, "sections": len(d.sections), "filename": "sample"}
                for d in existing[:len(SAMPLE_FILES)]
            ]
    finally:
        db.close()

    return [ingest_pdf(path) for path in SAMPLE_FILES]
