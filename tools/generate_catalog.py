#!/usr/bin/env python3
from __future__ import annotations

import csv
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
SOURCE_MODS = PROJECT / "source-mods"
RUNTIME_CORRECTIONS = PROJECT / "catalog" / "runtime-corrections.tsv"
BASE_16 = SOURCE_MODS / "3589154549" / "1.6"
ANIMALS_16 = SOURCE_MODS / "3589157997" / "1.6"

# Effective content roots for RimWorld 1.6 and the user's current modlist.
# Mutually exclusive/WIP integration directories are intentionally excluded.
DEF_ROOTS = [
    ("base", BASE_16 / "Defs"),
    ("base.royalty", BASE_16 / "DLC_Royalty" / "Defs"),
    ("base.biotech", BASE_16 / "DLC_Biotech" / "Defs"),
    ("base.anomaly", BASE_16 / "DLC_Anomaly" / "Defs"),
    ("base.odyssey", BASE_16 / "DLC_Odyssey" / "Defs"),
    ("base.ultratech", BASE_16 / "SHARED_MOD_UltratechWeapons" / "Defs"),
    ("base.vepsycasts", BASE_16 / "MOD_VE_Psycasts" / "Defs"),
    ("base.cryptoforge_odyssey", BASE_16 / "MOD_Cryptoforge-DLC_Odyssey" / "Defs"),
    ("animals", ANIMALS_16 / "Defs"),
    ("animals.alpha_implants", ANIMALS_16 / "LackOfMOD_AlphaImplants" / "Defs"),
    ("animals.royalty", ANIMALS_16 / "DLC_Royalty" / "Defs"),
]
KEYED_ROOTS = [
    ("base", BASE_16 / "Languages" / "English" / "Keyed"),
    ("animals", ANIMALS_16 / "Languages" / "English" / "Keyed"),
]
TRANSLATABLE_TAGS = {
    "label", "description", "jobString", "tipExtra", "tipExtraYellowTitle",
    "labelNoun", "visualLabel", "reportString", "fuelLabelString", "fuelLevelString",
}


def load_runtime_corrections():
    if not RUNTIME_CORRECTIONS.exists():
        return []
    with RUNTIME_CORRECTIONS.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    required = {
        "action", "kind", "def_type", "key", "english", "french", "sources",
    }
    if not rows or set(rows[0]) != required:
        raise ValueError(f"Invalid runtime corrections schema: {RUNTIME_CORRECTIONS}")
    for row in rows:
        if row["action"] not in {"add", "remove"}:
            raise ValueError(f"Invalid runtime correction action: {row['action']}")
    return rows


def catalog_identity(row):
    return (row["kind"], row["def_type"], row["key"])


def apply_runtime_corrections(rows):
    by_identity = {catalog_identity(row): row for row in rows}
    for correction in load_runtime_corrections():
        identity = catalog_identity(correction)
        if correction["action"] == "remove":
            if identity not in by_identity:
                raise ValueError(
                    f"Runtime removal no longer exists in source catalog: {identity}"
                )
            del by_identity[identity]
            continue
        existing = by_identity.get(identity)
        if existing and existing["english"] != correction["english"]:
            raise ValueError(
                f"Runtime addition conflicts with source English: {identity}"
            )
        by_identity[identity] = {
            field: correction[field]
            for field in ["kind", "def_type", "key", "english", "french", "sources"]
        }
    return sorted(by_identity.values(), key=catalog_identity)


def effective_source_identities():
    identities = {
        ("DefInjected", def_type, key)
        for def_type, key in inventory_defs()
    }
    identities.update(("Keyed", "Keyed", key) for key in inventory_keyed())
    for correction in load_runtime_corrections():
        identity = catalog_identity(correction)
        if correction["action"] == "remove":
            identities.discard(identity)
        else:
            identities.add(identity)
    return identities


def child_segment(parent: ET.Element, child: ET.Element) -> str:
    if child.tag != "li":
        return child.tag
    siblings = [node for node in list(parent) if node.tag == "li"]
    return str(siblings.index(child))


def walk_translatable(node: ET.Element, path: list[str]):
    for child in list(node):
        segment = child_segment(node, child)
        child_path = path + [segment]
        full_path = ".".join(child_path)
        is_rule_string = ".generalRules.rulesStrings." in f".{full_path}."
        if (child.tag in TRANSLATABLE_TAGS or is_rule_string) and not list(child) and (child.text or "").strip():
            yield full_path, (child.text or "").strip()
        yield from walk_translatable(child, child_path)


def inventory_defs():
    records: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for source_name, source_root in DEF_ROOTS:
        if not source_root.exists():
            continue
        for xml_path in sorted(source_root.rglob("*.xml")):
            root = ET.parse(xml_path).getroot()
            for definition in list(root):
                def_name = (definition.findtext("defName") or "").strip()
                if not def_name:
                    continue
                for path, value in walk_translatable(definition, []):
                    key = f"{def_name}.{path}"
                    records[(definition.tag, key)].append({
                        "source": source_name,
                        "file": str(xml_path.relative_to(source_root)),
                        "english": value,
                    })
    return records


def inventory_keyed():
    keyed: dict[str, list[dict[str, str]]] = defaultdict(list)
    for source_name, lang_root in KEYED_ROOTS:
        if not lang_root.exists():
            continue
        for xml_path in sorted(lang_root.rglob("*.xml")):
            root = ET.parse(xml_path).getroot()
            for child in list(root):
                keyed[child.tag].append({
                    "source": source_name,
                    "file": str(xml_path.relative_to(lang_root)),
                    "english": (child.text or "").strip(),
                })
    return keyed


def main():
    out = PROJECT / "catalog"
    out.mkdir(parents=True, exist_ok=True)
    old_translations = {}
    old_catalog = out / "catalog.tsv"
    if old_catalog.exists():
        with old_catalog.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                old_translations[(row["kind"], row["def_type"], row["key"], row["english"])] = row["french"]

    records = inventory_defs()
    conflicts = []
    rows = []
    for (def_type, key), occurrences in sorted(records.items()):
        values = sorted({item["english"] for item in occurrences})
        if len(values) > 1:
            conflicts.append((def_type, key, " | ".join(values), len(occurrences)))
        identity = ("DefInjected", def_type, key, values[0])
        rows.append({
            "kind": "DefInjected", "def_type": def_type, "key": key,
            "english": values[0], "french": old_translations.get(identity, ""),
            "sources": ",".join(sorted({item["source"] for item in occurrences})),
        })

    keyed = inventory_keyed()
    for key, occurrences in sorted(keyed.items()):
        values = sorted({item["english"] for item in occurrences})
        if len(values) > 1:
            conflicts.append(("Keyed", key, " | ".join(values), len(occurrences)))
        identity = ("Keyed", "Keyed", key, values[0])
        rows.append({
            "kind": "Keyed", "def_type": "Keyed", "key": key,
            "english": values[0], "french": old_translations.get(identity, ""),
            "sources": ",".join(sorted({item["source"] for item in occurrences})),
        })

    rows = apply_runtime_corrections(rows)

    with (out / "catalog.tsv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["kind", "def_type", "key", "english", "french", "sources"],
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)
    with (out / "conflicts.tsv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["def_type", "key", "english_values", "occurrences"])
        writer.writerows(conflicts)
    print(f"Catalog: {len(rows)} entries")
    print(f"DefInjected: {sum(row['kind'] == 'DefInjected' for row in rows)}")
    print(f"Keyed: {sum(row['kind'] == 'Keyed' for row in rows)}")
    print(f"Conflicts: {len(conflicts)}")
    print(f"Runtime corrections: {len(load_runtime_corrections())}")


if __name__ == "__main__":
    main()
