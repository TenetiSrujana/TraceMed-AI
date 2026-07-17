from app.database.database import SessionLocal
from app.database.models import Section
from app.services.versioning import VersionComparator

db = SessionLocal()

sections = db.query(Section).all()

# Simulate Version 2
new_sections = []

for sec in sections:

    sec_copy = Section(
        semantic_id=sec.semantic_id,
        content_hash=sec.content_hash,
        title=sec.title,
        content=sec.content,
    )

    new_sections.append(sec_copy)

# Simulate one modified section
new_sections[0].content_hash = "changed_hash"

comparator = VersionComparator()

result = comparator.compare(
    sections,
    new_sections,
)

print("\nComparison Report\n")

print("Added      :", len(result["added"]))
print("Deleted    :", len(result["deleted"]))
print("Modified   :", len(result["modified"]))
print("Unchanged  :", len(result["unchanged"]))

if result["modified"]:
    print("\nModified Sections:\n")

    for old_sec, new_sec in result["modified"]:
        print(old_sec.semantic_id)
        print(old_sec.title)