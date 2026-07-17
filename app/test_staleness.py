from app.database.database import SessionLocal
from app.database.models import Section, GeneratedTestCase
from app.services.versioning import VersionComparator
from app.services.staleness import StalenessDetector

db = SessionLocal()

sections = db.query(Section).all()

new_sections = []

for sec in sections:

    copy = Section(
        semantic_id=sec.semantic_id,
        content_hash=sec.content_hash,
        title=sec.title,
        content=sec.content,
    )

    new_sections.append(copy)

# Simulate a modified requirement
new_sections[0].content_hash = "new_hash"

comparison = VersionComparator().compare(
    sections,
    new_sections,
)

detector = StalenessDetector(db)

count = detector.mark_stale(
    comparison["modified"]
)

print(f"\nMarked {count} test case(s) as stale.\n")

print("Database Status:\n")

for tc in db.query(GeneratedTestCase).all():

    print(
        f"ID: {tc.id} | "
        f"Section: {tc.section_id} | "
        f"Stale: {tc.stale}"
    )