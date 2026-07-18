#!/usr/bin/env python3
from __future__ import annotations

import csv
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "catalog" / "catalog.tsv"
CONFLICT_ASSEMBLIES = {
    "Assemble_BM_SpacerMonoClawCombatModule",
    "Assemble_BM_SpacerPlasmaClawCombatModule",
}
rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
canon = {
    row["key"][:-6]: row["french"].strip()
    for row in rows
    if row["def_type"] == "ThingDef"
    and row["key"].endswith(".label")
    and "module" in row["english"].lower()
}


def suffix_after_context(text: str, operation: str) -> str:
    if operation == "install":
        markers = (" dans ", " sur ")
    elif operation == "remove":
        markers = (
            " d’une partie", " d'une partie", " d’un implant", " d'un implant",
            " d’une prothèse", " d'une prothèse", " de la partie", " de l’implant",
            " de l'implant", " de la prothèse",
        )
    else:
        return ""
    positions = [(text.find(marker), marker) for marker in markers if marker in text]
    if not positions:
        return ""
    position, _ = min(positions)
    return text[position:]


def linked_def(root: str) -> str | None:
    candidate_root = root[len("Assemble_"):] if root.startswith("Assemble_") else root
    candidates = [name for name in canon if candidate_root == name or candidate_root.startswith(name + "_")]
    return max(candidates, key=len) if candidates else None


changed = 0
for row in rows:
    if row["def_type"] != "RecipeDef":
        continue
    root, field = row["key"].split(".", 1)
    if field not in {"label", "description", "jobString"}:
        continue
    definition = linked_def(root)
    if not definition:
        continue
    canonical = canon[definition]
    old = row["french"]
    if root.startswith("Assemble_"):
        if root in CONFLICT_ASSEMBLIES:
            continue
        if field == "label":
            new = f"assembler le {canonical}"
        elif field == "description":
            new = f"Assemblez le {canonical}."
        else:
            new = f"Assemblage du {canonical}."
    elif "_Install" in root:
        suffix = suffix_after_context(old, "install")
        if field == "label":
            new = f"installer le {canonical}{suffix}"
        elif field == "description":
            new = f"Installez le {canonical}{suffix}"
            if not new.endswith("."):
                new += "."
        else:
            new = f"Installation du {canonical}{suffix}"
            if not new.endswith("."):
                new += "."
    elif "_Remove" in root:
        suffix = suffix_after_context(old, "remove")
        if field == "label":
            new = f"retirer le {canonical}{suffix}"
        elif field == "description":
            new = f"Retirez le {canonical}{suffix}"
            if not new.endswith("."):
                new += "."
        else:
            new = f"Retrait du {canonical}{suffix}"
            if not new.endswith("."):
                new += "."
    else:
        continue
    if new != old:
        row["french"] = new
        changed += 1

with CATALOG.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), delimiter="\t")
    writer.writeheader()
    writer.writerows(rows)
print(f"Harmonized {changed} RecipeDef strings with canonical object names")
