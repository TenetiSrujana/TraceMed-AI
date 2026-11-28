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

Return the response in Markdown using the following format.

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