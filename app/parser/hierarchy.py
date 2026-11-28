from typing import Dict, List

from app.utils.helpers import generate_hash


class HierarchyBuilder:
    """
    Builds a hierarchical tree from parsed PDF nodes.
    """

    def __init__(self):
        self.root = {
            "title": "ROOT",
            "document_title": "",
            "children": []
        }

    def build(self, nodes: List[Dict]) -> Dict:
        """
        Convert flat parser output into a hierarchy.

        Structure:

        ROOT
        ├── Document Title
        ├── 1. Heading
        │     ├── 1.1 Heading
        │     └── Paragraphs
        ├── 2. Heading
        │     ├── 2.1 Heading
        │     └── Paragraphs
        """

        stack = [self.root]

        for node in nodes:

            # -----------------------------
            # Document Title
            # -----------------------------
            if node["type"] == "document_title":
                self.root["document_title"] = node["title"]
                continue

            # -----------------------------
            # Paragraph
            # -----------------------------
            if node["type"] == "paragraph":

                if len(stack) > 1:
                    stack[-1]["content"].append(node["body"])

                continue

            # -----------------------------
            # Heading
            # -----------------------------
            level = node["level"]

            current = {
                "title": node["title"],
                "page": node["page"],
                "level": level,
                "semantic_id": "",
                "content_hash": "",
                "children": [],
                "content": []
            }

            while len(stack) > level:
                stack.pop()

            # Stable ID from the heading path (e.g. "4. alarms > 4.3 alarm
            # thresholds"), so the same section gets the same ID in every
            # version of the document.
            path = [s["title"] for s in stack[1:]] + [node["title"]]
            current["semantic_id"] = generate_hash(
                " > ".join(t.lower() for t in path)
            )

            stack[-1]["children"].append(current)

            stack.append(current)

        self._compute_hashes(self.root)

        return self.root

    def _compute_hashes(self, node):
        """
        Hash heading + body text once all paragraphs are attached,
        so a change in the requirement text changes the hash.
        """

        for child in node["children"]:
            # Join all words with single spaces, so a line break that only
            # moved in the PDF layout does not count as a change
            text = child["title"] + " " + " ".join(child["content"])
            child["content_hash"] = generate_hash(" ".join(text.split()))
            self._compute_hashes(child)

    def print_tree(self, node=None, indent=0):
        """
        Pretty-print the hierarchy tree.
        """

        if node is None:
            node = self.root

            print("\nDocument Title:")
            print(node["document_title"])
            print()

        if node["title"] != "ROOT":
            print("    " * indent + "📁 " + node["title"])

        for paragraph in node.get("content", []):
            preview = paragraph[:80]
            if len(paragraph) > 80:
                preview += "..."
            print("    " * (indent + 1) + f"📄 {preview}")

        for child in node.get("children", []):
            self.print_tree(child, indent + 1)

    def count_sections(self, node=None):
        """
        Count total heading sections.
        """

        if node is None:
            node = self.root

        count = 0

        if node["title"] != "ROOT":
            count += 1

        for child in node["children"]:
            count += self.count_sections(child)

        return count

    def count_paragraphs(self, node=None):
        """
        Count total paragraph blocks.
        """

        if node is None:
            node = self.root

        total = len(node.get("content", []))

        for child in node["children"]:
            total += self.count_paragraphs(child)

        return total