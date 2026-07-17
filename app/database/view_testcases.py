from app.database.database import SessionLocal
from app.database.models import GeneratedTestCase

db = SessionLocal()

testcases = db.query(GeneratedTestCase).all()

print("\nGenerated Test Cases\n")

for tc in testcases:
    print("-" * 60)
    print(f"ID         : {tc.id}")
    print(f"Section ID : {tc.section_id}")
    print(f"Model      : {tc.llm_model}")
    print(f"Created At : {tc.created_at}")
    print(f"Stale      : {tc.stale}")
    print("\nTest Case:\n")
    print(tc.test_case)