"""
Free, instant check for vague wording in requirements.

A requirement is testable only if a tester can say PASS or FAIL.
Words like "approximately" or "easy" make that impossible, so we
flag them before any test case is written.

Categories follow common requirements-writing guidance
(e.g. INCOSE rules: use "shall", avoid subjective or unbounded terms).
"""

import re
import unicodedata

VAGUE_TERMS = {
    "Unclear amount": [
        "approximately", "about", "around", "roughly", "nearly",
        "several", "some", "various", "many", "few",
        "minimal", "maximal", "sufficient", "adequate",
        "significant", "lightly",
    ],
    "Subjective word": [
        "easy", "easily", "user-friendly", "simple", "fast", "quickly",
        "rapid", "slow", "soft", "normal", "typical", "typically",
        "reliable", "robust", "efficient", "appropriate", "reasonable",
    ],
    "Weak obligation": [
        "should", "may", "might", "could", "recommends", "recommended",
        "if possible", "as needed", "where applicable",
    ],
    "Undefined reference": [
        "applicable regulations", "relevant standards",
        "relevant clinical accuracy standards", "etc", "and so on",
        "most commonly", "generally", "usually",
    ],
}

# One compiled pattern per term, matching whole words only
_PATTERNS = [
    (category, term, re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE))
    for category, terms in VAGUE_TERMS.items()
    for term in terms
]


def find_vague_terms(text: str):
    """
    Return the vague terms found in a requirement, e.g.
    [{"term": "approximately", "category": "Unclear amount"}]
    """

    # PDFs often store "fi" as one ligature character; NFKC turns it back
    text = unicodedata.normalize("NFKC", text or "")

    found = []
    seen = set()

    for category, term, pattern in _PATTERNS:
        if term in seen:
            continue

        if pattern.search(text):
            found.append({"term": term, "category": category})
            seen.add(term)

    # "relevant clinical accuracy standards" already covers "relevant standards"
    terms = {f["term"] for f in found}
    return [
        f for f in found
        if not any(f["term"] != t and f["term"] in t for t in terms)
    ]
