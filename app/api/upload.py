from fastapi import APIRouter, UploadFile, File, HTTPException
import shutil
import os

from app.parser.pdf_parser import PDFParser
from app.parser.hierarchy import HierarchyBuilder
from app.database.storage import DatabaseManager

router = APIRouter()


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    # Create data folder
    os.makedirs("data", exist_ok=True)

    # Keep only the bare file name, so "../x" cannot write outside data/
    filename = os.path.basename(file.filename or "")

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file")

    # Save uploaded PDF
    file_path = os.path.join("data", filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Parse PDF
    parser = PDFParser(file_path)

    nodes = parser.parse()

    # Build hierarchy
    builder = HierarchyBuilder()

    tree = builder.build(nodes)

    # Save to database
    db = DatabaseManager()

    document_id = db.save_document(tree)

    return {
        "message": "Document uploaded and parsed successfully",
        "document_id": document_id,
        "sections": len(nodes),
        "filename": filename
    }