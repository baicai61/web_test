"""题库条目构造辅助。"""

from typing import Any


def q(stem: str, options: list[str], answer: int, explanation: str) -> dict[str, Any]:
    if answer < 0 or answer >= len(options):
        raise ValueError(f"answer index {answer} out of range for: {stem[:40]}")
    return {
        "stem": stem,
        "options": options,
        "answer": answer,
        "explanation": explanation,
    }
