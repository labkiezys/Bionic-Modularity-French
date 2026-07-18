#!/usr/bin/env python3
from __future__ import annotations

import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from generate_catalog import inventory_defs, inventory_keyed

PROJECT = Path(__file__).resolve().parents[1]
CATALOG = PROJECT / "catalog" / "catalog.tsv"
LANGUAGE_ROOT = PROJECT / "Languages" / "French"
PLACEHOLDER_RE = re.compile(r"\\\\n|\{[^{}]+\}|\[[a-z0-9_]+\]|\bTarget[A-Z]\b")
NUMBER_RE = re.compile(r"(?<![A-Za-z])[-+−]?\d+(?:[.,]\d+)?%?")
SYMBOLS = ["×", "·", "★", "~", "=", "※"]


def read_language_entries():
    entries: dict[tuple[str, str], str] = {}
    duplicates = []
    xml_files = sorted(LANGUAGE_ROOT.rglob("*.xml"))
    for path in xml_files:
        root = ET.parse(path).getroot()
        if root.tag != "LanguageData":
            raise AssertionError(f"Wrong root in {path}: {root.tag}")
        kind = "Keyed" if "Keyed" in path.parts else path.parent.name
        for child in list(root):
            identity = (kind, child.tag)
            if identity in entries:
                duplicates.append(identity)
            entries[identity] = child.text or ""
    return xml_files, entries, duplicates


def main():
    rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
    expected = {
        (("Keyed" if row["kind"] == "Keyed" else row["def_type"]), row["key"]): row
        for row in rows
    }
    source_expected = set(inventory_defs()) | {("Keyed", key) for key in inventory_keyed()}
    catalog_expected = {
        (("Keyed" if row["kind"] == "Keyed" else row["def_type"]), row["key"])
        for row in rows
    }
    xml_files, actual, duplicates = read_language_entries()
    errors = []
    if source_expected != catalog_expected:
        errors.append(
            f"catalog/source mismatch: missing {len(source_expected - catalog_expected)}, "
            f"extra {len(catalog_expected - source_expected)}"
        )
    if duplicates:
        errors.append(f"duplicate keys: {len(duplicates)}")
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    if missing:
        errors.append(f"missing keys: {len(missing)}")
    if extra:
        errors.append(f"extra keys: {len(extra)}")
    placeholder_errors = []
    number_errors = []
    symbol_errors = []
    grammar_errors = []
    empty_errors = []
    unchanged = []
    for identity, row in expected.items():
        french = actual.get(identity, "")
        english = row["english"]
        if not french.strip():
            empty_errors.append(identity)
        if Counter(PLACEHOLDER_RE.findall(english)) != Counter(PLACEHOLDER_RE.findall(french)):
            placeholder_errors.append(identity)
        if Counter(NUMBER_RE.findall(english)) != Counter(NUMBER_RE.findall(french)):
            number_errors.append(identity)
        for symbol in SYMBOLS:
            if english.count(symbol) != french.count(symbol):
                symbol_errors.append((identity, symbol))
        if "->" in english:
            prefix = english.split("->", 1)[0] + "->"
            if not french.startswith(prefix):
                grammar_errors.append(identity)
        if english == french:
            unchanged.append(identity)
    if placeholder_errors:
        errors.append(f"placeholder mismatches: {len(placeholder_errors)}")
    if number_errors:
        errors.append(f"number mismatches: {len(number_errors)}")
    if symbol_errors:
        errors.append(f"symbol mismatches: {len(symbol_errors)}")
    if grammar_errors:
        errors.append(f"grammar prefix mismatches: {len(grammar_errors)}")
    if empty_errors:
        errors.append(f"empty translations: {len(empty_errors)}")
    print(f"XML files parsed: {len(xml_files)}")
    print(f"Coverage: {len(actual)}/{len(expected)}")
    print(f"Keyed: {sum(identity[0] == 'Keyed' for identity in actual)}")
    print(f"DefInjected: {sum(identity[0] != 'Keyed' for identity in actual)}")
    print(f"Duplicate keys: {len(duplicates)}")
    print(f"Placeholder mismatches: {len(placeholder_errors)}")
    print(f"Number mismatches: {len(number_errors)}")
    print(f"Symbol mismatches: {len(symbol_errors)}")
    print(f"Grammar prefix mismatches: {len(grammar_errors)}")
    print(f"Empty translations: {len(empty_errors)}")
    print(f"Unchanged review queue: {len(unchanged)}")
    if errors:
        for error in errors:
            print("ERROR:", error, file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
