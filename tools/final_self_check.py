#!/usr/bin/env python3
from __future__ import annotations

import csv
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "catalog.tsv"
if len(sys.argv) > 2:
    raise SystemExit("Usage: final_self_check.py [archive.zip]")
ARCHIVE = (
    Path(sys.argv[1]).resolve()
    if len(sys.argv) == 2
    else ROOT / "dist" / "BionicModularity-French-1.0.0.zip"
)

rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
errors: list[str] = []

banned = {
    "accord jambe": ("n’importe quel jambe", "n'importe quel jambe"),
    "contresens while": ("Tant que l'hôte est protégé de l'explosion", "Tant que l’hôte est protégé de l’explosion"),
    "faux ami talon": ("talon à venin",),
    "PowerStrike électrique": ("frappe électrique",),
    "mécanoïde": ("amas mécanique orbital", "cibleurs de amas"),
    "ultremonde": ("mondes scintillants", "de ultremondes"),
    "accord appartenance": ("quel que soit leur appartenance",),
    "accord obus": ("chargé de obus",),
    "accord monosabre": ("d'une monosabre", "d’une monosabre"),
    "accord go-juice": ("effet de la go-juice (synthétisée)",),
    "marteau Zeus": ("composants marteau Zeus",),
    "lecteur du Vide": ("lecteur vide",),
    "go-juice": ("jus de fruits",),
}
for name, needles in banned.items():
    hits = [(r["def_type"], r["key"]) for r in rows for needle in needles if needle in r["french"]]
    if hits:
        errors.append(f"{name}: {len(hits)} résidu(s), ex. {hits[:3]}")

index = {(r["def_type"], r["key"]): r for r in rows}

immunizers = ["Flu", "LungRot", "Malaria", "Plague", "Scaria", "SleepingSickness"]
for name in immunizers:
    key = ("ThingDef", f"BM_Spacer{name}ImmunizerSupportModule.description")
    value = index.get(key, {}).get("french", "")
    if "son porteur" not in value:
        errors.append(f"immuniseur sans bénéficiaire explicite: {key[1]}")

deadlife_key = ("ThingDef", "BM_SpacerDeadlifeBurstAbilityModule.description")
deadlife = index.get(deadlife_key, {}).get("french", "")
for required in ("bras ou de jambe", "nuage de poussière de non-vie", "autour de son utilisateur"):
    if required not in deadlife:
        errors.append(f"décharge de non-vie: segment absent: {required}")
for forbidden in ("colonne vertébrale", "réanime temporairement"):
    if forbidden in deadlife:
        errors.append(f"décharge de non-vie: contresens résiduel: {forbidden}")

for r in rows:
    if r["def_type"] == "RecipeDef" and "_RemoveFromNatural." in r["key"] and "animals" in r["sources"]:
        if "humain" in r["french"]:
            errors.append(f"recette Animals mentionnant humain: {r['key']}")

powerstrike_rows = [r for r in rows if "Powerstrike" in r["key"] or "PowerStrike" in r["key"]]
if not powerstrike_rows:
    errors.append("famille PowerStrike introuvable")
for r in powerstrike_rows:
    if (r["key"].endswith(".label") or r["def_type"] == "RecipeDef") and "frappe électrique" in r["french"]:
        errors.append(f"ancien nom PowerStrike: {r['key']}")

expected_xml = sorted(
    [
        ROOT / "About" / "About.xml",
        ROOT / "About" / "Preview.png",
        ROOT / "README.md",
    ]
    + list((ROOT / "Languages").rglob("*.xml"))
)
with zipfile.ZipFile(ARCHIVE) as zf:
    if zf.testzip() is not None:
        errors.append("CRC ZIP invalide")
    file_members = [name for name in zf.namelist() if not name.endswith("/")]
    if len(file_members) != len(set(file_members)):
        errors.append("membres ZIP dupliqués")
    if len(file_members) != len(expected_xml):
        errors.append(f"manifeste ZIP: {len(file_members)} fichiers au lieu de {len(expected_xml)}")
    for path in expected_xml:
        rel = path.relative_to(ROOT).as_posix()
        candidates = [name for name in file_members if name.endswith("/" + rel)]
        if len(candidates) != 1:
            errors.append(f"archive: membre absent/ambigu: {rel}")
        elif zf.read(candidates[0]) != path.read_bytes():
            errors.append(f"archive différente de l'arbre: {rel}")

print(f"Catalogue contrôlé: {len(rows)} entrées")
print(f"Famille PowerStrike contrôlée: {len(powerstrike_rows)} entrées")
print(f"Immuniseurs contrôlés: {len(immunizers)}")
print(f"Archive contrôlée: {ARCHIVE}")
if errors:
    print(f"ÉCHEC: {len(errors)} anomalie(s)")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)
print("RÉSULTAT: PASS")
