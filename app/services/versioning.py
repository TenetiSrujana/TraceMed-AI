from app.database.models import Section


class VersionComparator:

    def compare(self, old_sections, new_sections):

        old_map = {
            sec.semantic_id: sec
            for sec in old_sections
        }

        new_map = {
            sec.semantic_id: sec
            for sec in new_sections
        }

        added = []
        deleted = []
        modified = []
        unchanged = []

        # Compare old → new
        for semantic_id, old_sec in old_map.items():

            if semantic_id not in new_map:
                deleted.append(old_sec)

            else:
                new_sec = new_map[semantic_id]

                if old_sec.content_hash == new_sec.content_hash:
                    unchanged.append(new_sec)
                else:
                    modified.append(
                        (old_sec, new_sec)
                    )

        # Find newly added sections
        for semantic_id, new_sec in new_map.items():

            if semantic_id not in old_map:
                added.append(new_sec)

        return {
            "added": added,
            "deleted": deleted,
            "modified": modified,
            "unchanged": unchanged,
        }