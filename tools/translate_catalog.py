#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import re
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
CATALOG = PROJECT / "catalog" / "catalog.tsv"
CACHE = PROJECT / "catalog" / "translations-cache.json"

GLOSSARY = {
    "Combat": "Combat",
    "Ability": "Capacité",
    "Utility": "Utilitaire",
    "Support": "Soutien",
    "Work": "Travail",
    "Occupies slot:": "Occupe l’emplacement :",
    "Occupied slot:": "Emplacement occupé :",
    "Fuel:": "Carburant :",
    "Fuel level:": "Niveau de carburant :",
    "Synchronized": "Synchronisé",
    "jump": "saut",
}
TOKEN_RE = re.compile(
    r"(?:^|(?<=\\n))[A-Za-z0-9_]+->|\\\\n|\{[^{}]+\}|\[[a-z0-9_]+\]|\bTarget[A-Z]\b|"
    r"(?<![A-Za-z])[-+−]?\d+(?:[.,]\d+)*%?|[×·★~=※]|<[^<>]+>"
)


def protect(text: str):
    tokens: list[str] = []

    def repl(match: re.Match[str]) -> str:
        tokens.append(match.group(0))
        return f"ZXQPH{len(tokens) - 1}QXZ"

    return TOKEN_RE.sub(repl, text), tokens


def restore(text: str, tokens: list[str]) -> str:
    for index, token in enumerate(tokens):
        marker = f"ZXQPH{index}QXZ"
        variants = {
            marker,
            marker.lower(),
            marker.replace("PH", " PH "),
            marker.lower().replace("ph", " ph "),
        }
        for variant in variants:
            text = text.replace(variant, token)
    return text


def google_translate(text: str) -> str:
    if text in GLOSSARY:
        return GLOSSARY[text]
    grammar_prefix = ""
    grammar_match = re.match(r"^[A-Za-z0-9_]+->", text)
    if grammar_match:
        grammar_prefix = grammar_match.group(0)
        text = text[len(grammar_prefix):]
    protected, tokens = protect(text)
    query = urllib.parse.urlencode(
        {"client": "gtx", "sl": "en", "tl": "fr", "dt": "t", "q": protected}
    )
    url = "https://translate.googleapis.com/translate_a/single?" + query
    last_error: Exception | None = None
    for attempt in range(6):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
            translated = "".join(part[0] for part in data[0] if part and part[0])
            translated = grammar_prefix + restore(translated, tokens).strip()
            if not translated:
                raise ValueError("empty translation")
            if "ZXQPH" in translated.upper().replace(" ", ""):
                raise ValueError(f"unrestored placeholder in {translated!r}")
            return translated
        except Exception as exc:
            last_error = exc
            time.sleep(min(2**attempt, 20))
    raise RuntimeError(f"Translation failed for {text!r}: {last_error}")


def save_cache(cache: dict[str, str]):
    temporary = CACHE.with_suffix(".tmp")
    temporary.write_text(json.dumps(cache, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(CACHE)


def main():
    rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    cache.update(GLOSSARY)
    pending = sorted({row["english"] for row in rows if row["english"] and row["english"] not in cache})
    print(f"Unique strings: {len({row['english'] for row in rows})}")
    print(f"Cached: {len(cache)}; pending: {len(pending)}")
    completed = 0
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(google_translate, text): text for text in pending}
        for future in as_completed(futures):
            source = futures[future]
            cache[source] = future.result()
            completed += 1
            if completed % 50 == 0:
                save_cache(cache)
                print(f"Translated {completed}/{len(pending)}")
    save_cache(cache)
    for row in rows:
        row["french"] = cache[row["english"]]
    with CATALOG.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Completed {len(rows)} catalog rows using {len(cache)} translations")


if __name__ == "__main__":
    main()
