from app.database.database import SessionLocal
from app.database.models import (
    Document,
    Section,
    GeneratedTestCase,
)


class DatabaseManager:

    def __init__(self):
        self.db = SessionLocal()

    def save_document(self, tree):

        document = Document(
            title=tree["document_title"],
            version="v1",
        )

        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)

        self._save_sections(
            document.id,
            tree["children"],
            None,
        )

        self.db.commit()

        return document.id

    def _save_sections(
        self,
        document_id,
        sections,
        parent_id,
    ):

        for sec in sections:

            obj = Section(
                document_id=document_id,
                parent_id=parent_id,
                title=sec["title"],
                content="\n".join(sec["content"]),
                page=sec["page"],
                level=sec["level"],
                semantic_id=sec["semantic_id"],
                content_hash=sec["content_hash"],
            )

            self.db.add(obj)
            self.db.commit()
            self.db.refresh(obj)

            self._save_sections(
                document_id,
                sec["children"],
                obj.id,
            )

    def save_testcase(
        self,
        section_id,
        testcase,
        model_name="gemini-flash-latest",
    ):

        tc = GeneratedTestCase(
            section_id=section_id,
            test_case=testcase,
            llm_model=model_name,
        )

        self.db.add(tc)
        self.db.commit()
        self.db.refresh(tc)

        return tc.id