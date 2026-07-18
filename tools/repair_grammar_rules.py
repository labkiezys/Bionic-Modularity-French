#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
from concurrent.futures import ThreadPoolExecutor

from translate_catalog import CACHE, CATALOG, google_translate, save_cache

rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
sources = sorted({row["english"] for row in rows if ".generalRules.rulesStrings." in row["key"]})
with ThreadPoolExecutor(max_workers=8) as pool:
    repaired = dict(zip(sources, pool.map(google_translate, sources)))
cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
cache.update(repaired)
save_cache(cache)
for row in rows:
    if ".generalRules.rulesStrings." in row["key"]:
        row["french"] = repaired[row["english"]]
with CATALOG.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), delimiter="\t")
    writer.writeheader()
    writer.writerows(rows)
print(f"Repaired {len(sources)} grammar rule strings")
