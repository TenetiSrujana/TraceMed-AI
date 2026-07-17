from app.database.models import GeneratedTestCase


class StalenessDetector:

    def __init__(self, db):
        self.db = db

    def mark_stale(self, modified_sections):

        count = 0

        for old_section, new_section in modified_sections:

            testcases = (
                self.db.query(GeneratedTestCase)
                .filter(
                    GeneratedTestCase.section_id == old_section.id
                )
                .all()
            )

            for tc in testcases:

                tc.stale = True
                count += 1

        self.db.commit()

        return count