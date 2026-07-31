import json
from typing import Any


class PromptBuilder:
    """Builds dynamic prompts for extraction tasks."""

    def build_prompt(self, documents: list[dict[str, Any]], applicant_id: str) -> str:
        document_summaries = []
        for document in documents:
            document_summaries.append(
                {
                    "type": document.get("type", "unknown"),
                    "text": document.get("text", ""),
                }
            )

        schema = {
            "fields": [
                {
                    "field": "Applicant Name",
                    "type": "string",
                },
                {
                    "field": "Date of Birth",
                    "type": "string",
                },
                {
                    "field": "Pension Type",
                    "type": "string",
                },
                {
                    "field": "Address",
                    "type": "string",
                },
            ]
        }

        return f"""
You are an expert document extraction engine.
Extract the requested fields from the provided documents for applicant_id={applicant_id}.
Return ONLY valid JSON matching this schema:
{json.dumps(schema, indent=2)}

Documents:
{json.dumps(document_summaries, indent=2)}

Rules:
- Extract values only when confidently supported by the text.
- If uncertain, set the value to null.
- Return a JSON object with a "fields" array.
- Each item must include: field, value, confidence, confidence_level, source_document, reason.
"""
