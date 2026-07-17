from app.parser.pdf_parser import PDFParser
from app.parser.hierarchy import HierarchyBuilder

from app.database.database import Base, engine
from app.database.storage import DatabaseManager

Base.metadata.create_all(bind=engine)

parser = PDFParser("data/ct200_manual.pdf")

nodes = parser.parse()

builder = HierarchyBuilder()

tree = builder.build(nodes)

db = DatabaseManager()

doc_id = db.save_document(tree)

print()

print("Document Saved Successfully!")

print("Document ID :", doc_id)