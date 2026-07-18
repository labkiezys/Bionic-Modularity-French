#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

from translate_catalog import CACHE, CATALOG, google_translate, save_cache

NUMBER_RE = re.compile(r"(?<![A-Za-z])[-+−]?\d+(?:[.,]\d+)?%?")
SYMBOLS = ["×", "·", "★", "~", "=", "※"]


def needs_repair(english: str, french: str) -> bool:
    if Counter(NUMBER_RE.findall(english)) != Counter(NUMBER_RE.findall(french)):
        return True
    return any(english.count(symbol) != french.count(symbol) for symbol in SYMBOLS)


def main():
    rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
    cache = json.loads(CACHE.read_text(encoding="utf-8"))
    sources = sorted({row["english"] for row in rows if needs_repair(row["english"], row["french"])})
    print(f"Repairing {len(sources)} unique strings")
    for index, source in enumerate(sources, 1):
        cache[source] = google_translate(source)
        if index % 25 == 0:
            print(f"Repaired {index}/{len(sources)}")
            save_cache(cache)
    save_cache(cache)
    for row in rows:
        row["french"] = cache[row["english"]]
    with CATALOG.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
