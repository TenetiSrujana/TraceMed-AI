from app.parser.hierarchy import HierarchyBuilder
from app.parser.pdf_parser import PDFParser
from app.services.diff import word_diff
from app.services.traceability import requirement_id, parse_testcase_id
from app.services.vagueness import find_vague_terms
from app.services.risk import risk_priority
from tests.conftest import V1, V2


def flatten(node, out=None):
    out = [] if out is None else out
    for child in node["children"]:
        out.append(child)
        flatten(child, out)
    return out


def load(path):
    return flatten(HierarchyBuilder().build(PDFParser(path).parse()))


def test_parser_builds_section_tree():
    tree = HierarchyBuilder().build(PDFParser(V1).parse())
    sections = flatten(tree)

    assert "CardioTrack" in tree["document_title"]
    assert len(sections) == 27
    # "2.1 General Specifications" is nested under "2. ..."
    chapter_2 = next(s for s in tree["children"] if s["title"].startswith("2."))
    assert any(c["title"].startswith("2.1") for c in chapter_2["children"])


def test_pdf_ligatures_are_cleaned():
    titles = [s["title"] for s in load(V1)]
    assert "2.1 General Specifications" in titles   # not "Speciﬁcations"


def test_semantic_ids_match_across_versions():
    v1 = {s["semantic_id"]: s for s in load(V1)}
    v2 = {s["semantic_id"]: s for s in load(V2)}

    added = v2.keys() - v1.keys()
    deleted = v1.keys() - v2.keys()
    modified = [k for k in v1.keys() & v2.keys()
                if v1[k]["content_hash"] != v2[k]["content_hash"]]

    assert len(added) == 1
    assert len(deleted) == 0
    assert len(modified) == 4   # 3 more differ only in PDF line breaks


def test_vague_checker_flags_vague_words():
    terms = {t["term"] for t in find_vague_terms(
        "Batteries provide approximately 300 cycles under typical use."
    )}
    assert terms == {"approximately", "typical"}


def test_vague_checker_passes_clear_requirement():
    assert find_vague_terms("The device shall deflate within 2 seconds.") == []


def test_word_diff_shows_changed_value():
    diff = word_diff("inflates to 180 mmHg", "inflates to 200 mmHg")
    assert {"type": "delete", "text": "180"} in diff
    assert {"type": "insert", "text": "200"} in diff


def test_ids_for_traceability():
    assert requirement_id("4.3 Alarm Thresholds", 9) == "REQ-4.3"
    assert requirement_id("Overview", 9) == "REQ-S9"
    assert parse_testcase_id("## Test Case ID\nTC-CT200-001\n## Objective", 5) == "TC-CT200-001"


def test_line_break_only_is_not_a_change():
    builder = HierarchyBuilder()
    nodes = [
        {"type": "heading", "title": "1. Cleaning", "page": 1, "level": 1},
        {"type": "paragraph", "body": "Wipe with a dry cloth."},
    ]
    nodes_v2 = [
        {"type": "heading", "title": "1. Cleaning", "page": 1, "level": 1},
        {"type": "paragraph", "body": "Wipe with a"},
        {"type": "paragraph", "body": "dry cloth."},
    ]
    old = builder.build(nodes)["children"][0]["content_hash"]
    new = HierarchyBuilder().build(nodes_v2)["children"][0]["content_hash"]
    assert old == new


def test_risk_priority():
    assert risk_priority("4.1 Overpressure Protection", "Device vents the cuff.")["level"] == "High"
    assert risk_priority("5.1 Storage", "Stores 100 readings per user.")["level"] == "Medium"
    assert risk_priority("6.1 Cleaning", "Wipe with a dry cloth.")["level"] == "Low"
