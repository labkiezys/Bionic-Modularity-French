#!/usr/bin/env python3
from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
CATALOG = PROJECT / "catalog" / "catalog.tsv"
RUN_DIR = Path("/tmp/wf_bionic_fr_review_Kzu99K")
FILES = [RUN_DIR / "fixes_small.tsv", RUN_DIR / "fixes_objects.tsv", RUN_DIR / "fixes_recipes.tsv"]
PLACEHOLDER_RE = re.compile(r"\\\\n|\{[^{}]+\}|\[[a-z0-9_]+\]|\bTarget[A-Z]\b|<[^<>]+>")
NUMBER_RE = re.compile(r"[-+−]?\d+(?:[.,]\d+)*%?")


def tokens(pattern: re.Pattern[str], text: str) -> Counter[str]:
    return Counter(pattern.findall(text))


rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
index = {(row["def_type"], row["key"]): row for row in rows}
seen: dict[tuple[str, str], Path] = {}
applied = 0
for path in FILES:
    if not path.exists():
        raise SystemExit(f"Missing override file: {path}")
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames != ["def_type", "key", "french"]:
            raise SystemExit(f"Invalid header in {path}: {reader.fieldnames}")
        for override in reader:
            identity = (override["def_type"], override["key"])
            if identity in seen:
                raise SystemExit(f"Duplicate override {identity} in {seen[identity]} and {path}")
            seen[identity] = path
            if identity not in index:
                raise SystemExit(f"Unknown catalog key in {path}: {identity}")
            source = index[identity]["english"]
            french = override["french"].strip()
            if not french:
                raise SystemExit(f"Empty override in {path}: {identity}")
            if tokens(PLACEHOLDER_RE, source) != tokens(PLACEHOLDER_RE, french):
                raise SystemExit(f"Placeholder mismatch in {path}: {identity}")
            if tokens(NUMBER_RE, source) != tokens(NUMBER_RE, french):
                raise SystemExit(f"Number mismatch in {path}: {identity}")
            if "->" in source:
                prefix = source.split("->", 1)[0] + "->"
                if not french.startswith(prefix):
                    raise SystemExit(f"Grammar prefix mismatch in {path}: {identity}")
            index[identity]["french"] = french
            applied += 1

with CATALOG.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), delimiter="\t")
    writer.writeheader()
    writer.writerows(rows)
print(f"Applied {applied} independently reviewed overrides")
