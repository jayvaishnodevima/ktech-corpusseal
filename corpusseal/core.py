"""Exact and character-shingle near duplicate checks across two JSONL splits."""
from __future__ import annotations
from collections import defaultdict
import json
from pathlib import Path
import re
import unicodedata


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    words = re.findall(r"\w+", text, re.UNICODE)
    return " ".join(words) if words else text.strip()


def grams(text: str) -> set[str]:
    if not text:
        return set()
    return {text[i:i + 5] for i in range(len(text) - 4)} or {text}


def read_jsonl(path: str | Path) -> list[dict]:
    rows = []
    ids = set()
    with Path(path).open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc.msg}") from exc
            if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"] or not isinstance(row.get("text"), str) or not row["text"].strip() or not isinstance(row.get("label"), str):
                raise ValueError(f"{path}:{line_no}: expected nonempty string id/text and string label")
            if row["id"] in ids:
                raise ValueError(f"{path}:{line_no}: duplicate id {row['id']!r}")
            ids.add(row["id"])
            rows.append(row)
    if not rows:
        raise ValueError(f"{path}: no rows")
    return rows


def scan(train: list[dict], test: list[dict], threshold: float = 0.75) -> dict:
    if type(threshold) not in (int, float) or not 0 < threshold <= 1:
        raise ValueError("threshold must be in (0, 1]")
    normalized = [normalize(row["text"]) for row in train]
    shingles = [grams(text) for text in normalized]
    index: dict[str, set[int]] = defaultdict(set)
    exact: dict[str, set[int]] = defaultdict(set)
    for i, (text, parts) in enumerate(zip(normalized, shingles)):
        exact[text].add(i)
        for part in parts:
            index[part].add(i)
    findings = []
    for row in test:
        text = normalize(row["text"])
        parts = grams(text)
        # Every pair above a positive Jaccard threshold shares a shingle.
        candidates = set(exact.get(text, set()))
        for part in parts:
            candidates.update(index.get(part, ()))
        for i in sorted(candidates):
            same = text == normalized[i]
            score = 1.0 if same else len(parts & shingles[i]) / len(parts | shingles[i])
            if score >= threshold:
                findings.append({"train_id": train[i]["id"], "test_id": row["id"], "kind": "exact" if same else "near", "similarity": round(score, 4), "label_conflict": train[i]["label"] != row["label"]})
    findings.sort(key=lambda item: (item["test_id"], -item["similarity"], item["train_id"]))
    return {"train_count": len(train), "test_count": len(test), "threshold": threshold, "leak_pairs": len(findings), "label_conflicts": sum(x["label_conflict"] for x in findings), "findings": findings}
