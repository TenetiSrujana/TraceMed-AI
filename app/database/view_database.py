from app.database.database import SessionLocal
from app.database.models import Document, Section

db = SessionLocal()

print("\n========== DOCUMENTS ==========\n")

documents = db.query(Document).all()

for doc in documents:
    print(f"ID      : {doc.id}")
    print(f"Title   : {doc.title}")
    print(f"Version : {doc.version}")
    print()

print("\n========== SECTIONS ==========\n")

sections = db.query(Section).order_by(Section.id).all()

for sec in sections:

    print("-" * 60)
    print(f"ID         : {sec.id}")
    print(f"Parent ID  : {sec.parent_id}")
    print(f"Level      : {sec.level}")
    print(f"Page       : {sec.page}")
    print(f"Title      : {sec.title}")

    preview = sec.content[:100] if sec.content else ""

    print(f"Content    : {preview}")