"""
Word-level difference between two versions of a requirement,
so the UI can show exactly what changed (red = removed, green = added).
"""

import difflib


def word_diff(old: str, new: str):
    """
    Returns a list like:
    [{"type": "equal", "text": "The device inflates to"},
     {"type": "delete", "text": "180"},
     {"type": "insert", "text": "200"}, ...]
    """

    old_words = (old or "").split()
    new_words = (new or "").split()

    matcher = difflib.SequenceMatcher(a=old_words, b=new_words, autojunk=False)
    parts = []

    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            parts.append({"type": "equal", "text": " ".join(old_words[i1:i2])})
        if op in ("delete", "replace"):
            parts.append({"type": "delete", "text": " ".join(old_words[i1:i2])})
        if op in ("insert", "replace"):
            parts.append({"type": "insert", "text": " ".join(new_words[j1:j2])})

    return parts
