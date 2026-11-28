"""
Risk priority for each requirement: High / Medium / Low.

In medical devices, testers check safety-critical rules first
(risk-based testing, the idea behind ISO 14971). This is a simple,
explainable keyword rule; an engineer should confirm the final level.
"""

import re
import unicodedata

HIGH = [
    "overpressure", "alarm", "error", "fault", "emergency", "safety",
    "injury", "contraindicat", "must not", "shall not", "should not",
    "abort", "deflat", "exceeds", "silenced",
]

MEDIUM = [
    "accuracy", "accurate", "calibrat", "battery", "measurement",
    "inflat", "display", "storage", "stores", "readings", "sync",
    "power", "pressure", "overwritten", "measure",
]


def risk_priority(title: str, content: str) -> dict:
    """
    Returns e.g. {"level": "High", "reason": "mentions 'overpressure'"}
    """

    text = unicodedata.normalize("NFKC", f"{title} {content}").lower()

    def found(words):
        # Return the full word as written, e.g. "contraindicated" for "contraindicat"
        hits = []
        for w in words:
            match = re.search(rf"\b{re.escape(w)}\w*", text)
            if match:
                hits.append(match.group(0))
        return hits

    # Any safety word -> High
    high = found(HIGH)
    if high:
        return {"level": "High", "reason": f"safety-related: '{high[0]}'"}

    # Two or more performance words -> Medium
    medium = found(MEDIUM)
    if len(medium) >= 2:
        return {"level": "Medium", "reason": "affects performance: '" + "', '".join(medium[:2]) + "'"}

    return {"level": "Low", "reason": "no safety or performance impact found"}
