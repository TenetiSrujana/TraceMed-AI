from app.database.database import SessionLocal
from app.database.models import Section
from app.database.storage import DatabaseManager
from app.services.llm import LLMService

# Database
db = SessionLocal()

manager = DatabaseManager()

llm = LLMService()

section = db.query(Section).first()

if section is None:
    print("No sections found.")
    exit()

print("Generating test cases...\n")

testcases = llm.generate_testcases(
    section.title,
    section.content,
)

print(testcases)

testcase_id = manager.save_testcase(
    section_id=section.id,
    testcase=testcases,
)

print(f"\nSaved Test Case ID: {testcase_id}")