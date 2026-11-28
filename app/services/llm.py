import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


class LLMService:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file.")

        # 60 s timeout so a slow call fails cleanly instead of hanging
        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=60_000),
        )

        # Configurable, so a retired model only needs an .env change
        self.model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

    def generate_testcases(self, section_title, section_content):

        prompt = f"""
You are a Senior Medical Device QA Engineer.

Generate professional software validation test cases for the following requirement.

Section Title:
{section_title}

Requirement:
{section_content}

Return ONLY one test case in Markdown. Start directly with "## Test Case ID".
No introduction, no closing remarks, no horizontal rules. Use this format:

## Test Case ID

## Objective

## Preconditions

## Test Steps
1.
2.
3.

## Expected Result

## Priority
"""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
            )

            return response.text

        except Exception as e:
            print(f"Gemini Error: {e}")
            return None

    def review_requirement(self, section_title, section_content, vague_terms):
        """
        Ask Gemini whether a requirement is testable and, if not,
        to rewrite it with measurable values. Returns a dict.
        """

        prompt = f"""
You are a Medical Device Requirements Reviewer.

A requirement is TESTABLE only if a tester can clearly decide PASS or FAIL.
Our rule checker flagged these words as possibly vague: {", ".join(vague_terms)}

Section Title:
{section_title}

Requirement:
{section_content}

Return JSON only, in exactly this shape:
{{
  "testable": true or false,
  "problems": ["short reason 1", "short reason 2"],
  "suggested_rewrite": "the requirement rewritten with 'shall' and measurable values"
}}

Rules:
- Keep each problem under 20 words.
- Do not invent facts; where a number is missing, write a placeholder like [X seconds].
- If the requirement is already testable, return an empty problems list and an empty suggested_rewrite.
"""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                ),
            )

            return json.loads(response.text)

        except Exception as e:
            print(f"Gemini Error: {e}")
            return None
