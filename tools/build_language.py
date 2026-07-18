#!/usr/bin/env python3
from __future__ import annotations

import csv
import shutil
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
CATALOG = PROJECT / "catalog" / "catalog.tsv"
LANGUAGE_ROOT = PROJECT / "Languages" / "French"


def indent(element: ET.Element, level: int = 0):
    prefix = "\n" + "  " * level
    if len(element):
        if not element.text or not element.text.strip():
            element.text = prefix + "  "
        for child in element:
            indent(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = prefix
    if level and (not element.tail or not element.tail.strip()):
        element.tail = prefix


def write_xml(path: Path, entries: list[tuple[str, str]]):
    root = ET.Element("LanguageData")
    for key, value in entries:
        child = ET.SubElement(root, key)
        child.text = value
    indent(root)
    tree = ET.ElementTree(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    tree.write(path, encoding="utf-8", xml_declaration=True, short_empty_elements=False)


def main():
    rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
    missing = [row["key"] for row in rows if not row["french"].strip()]
    if missing:
        raise SystemExit(f"Missing French translations: {len(missing)}")
    if LANGUAGE_ROOT.exists():
        shutil.rmtree(LANGUAGE_ROOT)
    grouped: dict[str, list[tuple[str, str]]] = defaultdict(list)
    keyed: list[tuple[str, str]] = []
    for row in rows:
        entry = (row["key"], row["french"])
        if row["kind"] == "Keyed":
            keyed.append(entry)
        else:
            grouped[row["def_type"]].append(entry)
    write_xml(LANGUAGE_ROOT / "Keyed" / "BionicModularity.xml", sorted(keyed))
    for def_type, entries in sorted(grouped.items()):
        write_xml(
            LANGUAGE_ROOT / "DefInjected" / def_type / f"BionicModularity_{def_type}.xml",
            sorted(entries),
        )
    print(f"Generated {len(rows)} translations in {len(grouped)} DefInjected files and 1 Keyed file")


if __name__ == "__main__":
    main()
