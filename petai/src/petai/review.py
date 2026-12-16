"""Resolve a private Petai history ID before preparing a Skills Tailor review."""

from pathlib import Path

from skills_tailor.review import file_records, petai_records
from skills_tailor.review import prepare as prepare_review

from petai.history import history


def prepare(source: str, target: str, start: int, end: int | None, skill: str | None) -> str:
    if source == "petai":
        records = petai_records(history(target))
    else:
        records = file_records(source, Path(target))
    return prepare_review(source, records, start, end, skill)
