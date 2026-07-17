from typing import Dict, List


class VersionComparator:
    """
    Compares two document trees using semantic IDs/content hashes.
    """

    def __init__(self):
        pass

    def flatten(self, tree: Dict) -> Dict[str, Dict]:
        """
        Convert hierarchy into:
        {
            title: node
        }
        """

        nodes = {}

        def dfs(node):

            for child in node.get("children", []):

                nodes[child["title"]] = child

                dfs(child)

        dfs(tree)

        return nodes

    def compare(self, old_tree: Dict, new_tree: Dict):

        old_nodes = self.flatten(old_tree)
        new_nodes = self.flatten(new_tree)

        added = []
        removed = []
        modified = []
        unchanged = []

        old_titles = set(old_nodes.keys())
        new_titles = set(new_nodes.keys())

        for title in new_titles - old_titles:
            added.append(title)

        for title in old_titles - new_titles:
            removed.append(title)

        for title in old_titles & new_titles:

            old_hash = old_nodes[title]["content_hash"]
            new_hash = new_nodes[title]["content_hash"]

            if old_hash == new_hash:
                unchanged.append(title)
            else:
                modified.append(title)

        return {
            "added": sorted(added),
            "removed": sorted(removed),
            "modified": sorted(modified),
            "unchanged": sorted(unchanged),
        }