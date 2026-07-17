from fastapi import APIRouter, UploadFile, File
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

    # Save uploaded PDF
    file_path = os.path.join("data", file.filename)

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
        "filename": file.filename
    }