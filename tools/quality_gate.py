#!/usr/bin/env python3
from __future__ import annotations

import csv
import re
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "catalog" / "catalog.tsv"
rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
issues: list[tuple[str, str, str]] = []

BANNED = {
    r"\bbody purist\b": "trait body purist non traduit",
    r"\bBrawler\b": "trait Brawler non traduit",
    r"\bPyromaniac\b": "trait Pyromaniac non traduit",
    r"\bfirefoam\b": "firefoam non traduit",
    r"\bJump Pack\b": "jump pack non traduit",
    r"\bradprojector\b": "radprojector non traduit",
    r"\bgoodies\b": "anglicisme goodies",
    r"moddeur de carrosserie": "contresens body modder",
    r"envies? de jus de fruits": "contresens go-juice cravings",
    r"\bvie morte\b": "calque deadlife",
    r"\bcornet\b": "contresens horn",
    r"\bcréneaux?\b": "contresens slot",
}
for row in rows:
    french = row["french"]
    english = row["english"]
    for pattern, reason in BANNED.items():
        if re.search(pattern, french, re.IGNORECASE):
            issues.append((row["key"], reason, french))
    if "plasteel" in english.lower() and re.search(r"\bplastique\b", french, re.IGNORECASE):
        issues.append((row["key"], "plasteel traduit par plastique", french))
    if "crypto" in english.lower() and re.search(r"cryptograph", french, re.IGNORECASE):
        issues.append((row["key"], "préfixe technologique crypto traduit par cryptographie", french))
    if " lens " in f" {english.lower()} " and re.search(r"\bobjectif\b", french, re.IGNORECASE):
        issues.append((row["key"], "lens traduit par objectif", french))
    if row["def_type"] == "RecipeDef" and row["key"].endswith(".label"):
        if french.endswith("."):
            issues.append((row["key"], "label de recette terminé par un point", french))
        if re.match(r"^(installez|retirez|assemblez|supprimez)\b", french, re.IGNORECASE):
            issues.append((row["key"], "label de recette à l'impératif", french))
    if row["def_type"] == "RecipeDef" and re.search(r"\bsupprim", french, re.IGNORECASE):
        issues.append((row["key"], "supprimer au lieu de retirer pour une opération", french))

print(f"Blocking lexical/style findings: {len(issues)}")
for key, reason, value in issues[:100]:
    print(f"{key}\t{reason}\t{value}")
if issues:
    raise SystemExit(1)
