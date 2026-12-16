"""The 12 fixed Bench A questions and their frozen run order."""
from __future__ import annotations

from pathlib import Path

import yaml

FILE = Path(__file__).resolve().parent / "questions.yaml"
ORDER_EXPECTED = ["Z1", "Z2", "Z5", "E1", "E2", "E6", "Z3", "Z4", "Z6", "E3", "E4", "E5"]
GALLERY = ["Z1", "Z2", "Z5", "E1", "E2", "E6"]


def load_questions() -> tuple[dict[str, str], list[str]]:
    d = yaml.safe_load(FILE.read_text(encoding="utf-8"))
    return {k: str(v).strip() for k, v in d["questions"].items()}, list(d["order"])
