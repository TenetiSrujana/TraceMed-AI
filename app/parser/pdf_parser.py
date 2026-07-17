import re
from typing import Dict, List

import fitz

from app.utils.helpers import (
    clean_text,
    generate_hash,
    generate_semantic_id,
)


class PDFParser:
    """
    Parses a PDF into structured nodes.

    Node Types:
    - document_title
    - heading
    - paragraph
    """

    def __init__(self, pdf_path: str):
        self.doc = fitz.open(pdf_path)

    def _get_heading_level(self, text: str):
        """
        Returns (is_heading, level)
        """

        patterns = [
            (r"^\d+\.\d+\.\d+\.\d+\s+[A-Za-z]", 4),
            (r"^\d+\.\d+\.\d+\s+[A-Za-z]", 3),
            (r"^\d+\.\d+\s+[A-Za-z]", 2),
            (r"^\d+\.\s+[A-Za-z]", 1),
        ]

        for pattern, level in patterns:
            if re.match(pattern, text):
                return True, level

        return False, 0

    def parse(self) -> List[Dict]:

        nodes = []

        document_title_found = False

        for page_number, page in enumerate(self.doc, start=1):

            page_dict = page.get_text("dict")

            for block in page_dict["blocks"]:

                if "lines" not in block:
                    continue

                block_text = ""
                font_sizes = []
                is_bold = False

                for line in block["lines"]:

                    for span in line["spans"]:

                        text = clean_text(span["text"])

                        if not text:
                            continue

                        block_text += text + " "

                        font_sizes.append(span["size"])

                        if "Bold" in span["font"]:
                            is_bold = True

                block_text = clean_text(block_text)

                if not block_text:
                    continue

                average_font = (
                    sum(font_sizes) / len(font_sizes)
                    if font_sizes
                    else 0
                )

                # ---------------------------------------------------
                # DOCUMENT TITLE
                # ---------------------------------------------------

                if (
                    not document_title_found
                    and page_number == 1
                    and average_font >= 18
                ):

                    nodes.append(
                        {
                            "title": block_text,
                            "body": "",
                            "page": page_number,
                            "font_size": round(average_font, 2),
                            "level": 0,
                            "type": "document_title",
                            "is_heading": False,
                            "content_hash": generate_hash(block_text),
                            "semantic_id": generate_semantic_id(),
                        }
                    )

                    document_title_found = True
                    continue

                # ---------------------------------------------------
                # HEADING DETECTION
                # ---------------------------------------------------

                is_heading, level = self._get_heading_level(block_text)

                # Non-numbered headings
                if (
                    not is_heading
                    and average_font >= 14
                    and is_bold
                    and len(block_text) < 120
                ):
                    is_heading = True
                    level = 1

                # Reject obvious numbered lists
                if is_heading and len(block_text) > 180:
                    is_heading = False
                    level = 0

                node = {
                    "title": block_text if is_heading else "",
                    "body": "" if is_heading else block_text,
                    "page": page_number,
                    "font_size": round(average_font, 2),
                    "level": level,
                    "type": "heading" if is_heading else "paragraph",
                    "is_heading": is_heading,
                    "content_hash": generate_hash(block_text),
                    "semantic_id": generate_semantic_id(),
                }

                nodes.append(node)

        return nodes