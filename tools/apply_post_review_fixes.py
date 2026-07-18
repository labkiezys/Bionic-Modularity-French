#!/usr/bin/env python3
from __future__ import annotations

import csv
import re
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "catalog" / "catalog.tsv"
rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))

EXACT = {
    ("ResearchProjectDef", "BM_ChemicalModules.generalRules.rulesStrings.2"):
        "subject_story->a vu un module [bm_chemical_devices] en action en s’abritant des tirs",
    ("ResearchProjectDef", "BM_AnomalyModules.generalRules.rulesStrings.8"):
        "subject_story->a utilisé un matériau anormal afin de produire des implants défiant la physique",
    ("ResearchProjectDef", "BM_AnomalyModules.generalRules.rulesStrings.13"):
        "subject_gerund->fabrication d’implants en bioferrite",
    ("ResearchProjectDef", "BM_AnomalyModules.generalRules.rulesStrings.14"):
        "subject_gerund->fabrication d’implants anormaux",
    ("ResearchProjectDef", "BM_AnomalyModules.generalRules.rulesStrings.15"):
        "subject_gerund->fabrication d’implants en bioferrite",
    ("ResearchProjectDef", "BM_SpacerBionicImplants.generalRules.rulesStrings.12"):
        "subject_gerund->construction de modules bioniques",
    ("ResearchProjectDef", "BM_SpacerBionicImplants_UltratechRepurposing.generalRules.rulesStrings.18"):
        "subject_gerund->assemblage de modules bioniques de niveau ultratechnologique",
    ("HediffDef", "BM_SpacerFertilityAdjusterUtilityModule.stages.0.label"): "Fertilité inhibée",
    ("ThoughtDef", "BM_BrawlerHappy.stages.1.description"):
        "Ils correspondent à mon style, je les aime bien.",
    ("AbilityDef", "BM_AuraModule_Attack_Cryo.description"):
        "Activez le module cryoprojecteur de cette personne. Il refroidira tous les espaces clos et provoquera une hypothermie chez tous les êtres à portée.",
    ("ThingDef", "BM_SpacerDeadlifeBurstAbilityModule.description"):
        "Un dispositif de haute technologie pouvant être installé dans tout remplacement artificiel de bras ou de jambe compatible. Ce module produit un nuage de poussière de non-vie autour de son utilisateur en libérant, par des ouvertures semblables à des évents, un mélange de produits chimiques volatils et d’archites dormants. La synchronisation avec d’autres modules du même modèle améliore son efficacité.",
    ("AbilityDef", "BM_SpacerDisruptorFlareAbilityModule_ThrowFlare_One.description"):
        "Déployez une fusée perturbatrice : elle produira un flash lumineux et une perturbation psychique locale. Celle-ci étourdit les créatures psychiquement sensibles, révèle celles qui sont invisibles et réduit brièvement leur conscience et leur vitesse de déplacement. La fusée continue ensuite de brûler et éclaire une vaste zone pendant un certain temps.",
    ("AbilityDef", "BM_SpacerDisruptorFlareAbilityModule_ThrowFlare_Two.description"):
        "Déployez une fusée perturbatrice : elle produira un flash lumineux et une perturbation psychique locale. Celle-ci étourdit les créatures psychiquement sensibles, révèle celles qui sont invisibles et réduit brièvement leur conscience et leur vitesse de déplacement. La fusée continue ensuite de brûler et éclaire une vaste zone pendant un certain temps.",
    ("AbilityDef", "BM_SpacerDisruptorFlareAbilityModule_ThrowFlare_Three.description"):
        "Déployez une fusée perturbatrice : elle produira un flash lumineux et une perturbation psychique locale. Celle-ci étourdit les créatures psychiquement sensibles, révèle celles qui sont invisibles et réduit brièvement leur conscience et leur vitesse de déplacement. La fusée continue ensuite de brûler et éclaire une vaste zone pendant un certain temps.",
    ("AbilityDef", "BM_SpacerDisruptorFlareAbilityModule_ThrowFlare_Four.description"):
        "Déployez une fusée perturbatrice : elle produira un flash lumineux et une perturbation psychique locale. Celle-ci étourdit les créatures psychiquement sensibles, révèle celles qui sont invisibles et réduit brièvement leur conscience et leur vitesse de déplacement. La fusée continue ensuite de brûler et éclaire une vaste zone pendant un certain temps.",
    ("HediffDef", "BM_SpacerHandTalonCombatModule.comps.1.tools.0.label"): "serre",
    ("ThingDef", "BM_SpacerFluImmunizerSupportModule.description"):
        "Un appareil de haute technologie pouvant être installé sur un rein ou toute prothèse rénale artificielle compatible. Ce modèle utilise des mécanites spécialisées et des systèmes de filtration avancés conçus pour détecter et combattre le virus de la grippe, ce qui confère à son porteur une immunité complète contre ce virus. Il reste largement inefficace contre les autres maladies et infections.",
    ("ThingDef", "BM_SpacerLungRotImmunizerSupportModule.description"):
        "Un appareil de haute technologie pouvant être installé sur un rein ou toute prothèse rénale artificielle compatible. Ce modèle utilise des mécanites spécialisées et des systèmes de filtration avancés conçus pour détecter et combattre la pourriture pulmonaire, ce qui confère à son porteur une immunité complète contre cette maladie. Il reste largement inefficace contre les autres maladies et infections.",
    ("ThingDef", "BM_SpacerMalariaImmunizerSupportModule.description"):
        "Un appareil de haute technologie pouvant être installé sur un rein ou toute prothèse rénale artificielle compatible. Ce modèle utilise des mécanites spécialisées et des systèmes de filtration avancés conçus pour détecter et combattre le paludisme et neutraliser le parasite responsable, ce qui confère à son porteur une immunité complète contre cette maladie. Il reste largement inefficace contre les autres maladies et infections.",
    ("ThingDef", "BM_SpacerPlagueImmunizerSupportModule.description"):
        "Un appareil de haute technologie pouvant être installé sur un rein ou toute prothèse rénale artificielle compatible. Ce modèle utilise des mécanites spécialisées et des systèmes de filtration avancés conçus pour détecter et combattre la peste, ce qui confère à son porteur une immunité complète contre cette maladie. Il reste largement inefficace contre les autres maladies et infections.",
    ("ThingDef", "BM_SpacerScariaImmunizerSupportModule.description"):
        "Un appareil de haute technologie pouvant être installé sur un rein ou toute prothèse rénale artificielle compatible. Ce modèle utilise des mécanites spécialisées et des systèmes de filtration avancés conçus pour détecter et combattre les infections de scaria, ce qui confère à son porteur une immunité complète contre celles-ci. Il reste largement inefficace contre les autres maladies et infections.",
    ("ThingDef", "BM_SpacerSleepingSicknessImmunizerSupportModule.description"):
        "Un appareil de haute technologie pouvant être installé sur un rein ou toute prothèse rénale artificielle compatible. Ce modèle utilise des mécanites spécialisées et des systèmes de filtration avancés conçus pour détecter et combattre la maladie du sommeil et neutraliser le parasite responsable, ce qui confère à son porteur une immunité complète contre cette maladie. Il reste largement inefficace contre les autres maladies et infections.",
}

REPLACEMENTS = {
    "module de cracheur de vie morte": "module de projection de non-vie",
    "module résurrection": "module résurrecteur",
    "fusil à chaîne": "fusil à pompe automatique",
    "chargé de obus": "chargé d’obus",
    "chargée de obus": "chargée d’obus",
    "sous-persona de lecteur vide": "sous-persona lecteur du Vide",
    "magprojecteur": "projecteur magnétique",
    "médicoprojecteur": "projecteur médical",
    "packs à faible protection": "packs de bouclier bas",
    "mono-épée": "monosabre",
    "épée à plasma": "épée plasma",
    "Zeushammer": "marteau Zeus",
    "Synchronisation : ": "Synchronisation : ",
    "d'une monosabre": "d'un monosabre",
    "d’une monosabre": "d’un monosabre",
    "effet de la go-juice (synthétisée)": "effet de la go-juice (synthétisé)",
    "composants marteau Zeus": "composants de marteau Zeus",
    "module crocs de venin": "module de crocs venimeux",
    "sous-persona de zoologiste": "sous-persona zoologiste",
    "propulseurs électriques miniaturisés": "mini-propulseurs motorisés",
    "Capsule piège IEM": "capsule de piège IEM",
    "queue de puissance": "queue PowerSlash",
    "mondes scintillants": "ultremondes",
    "cibleurs de amas": "cibleurs d’amas",
    "crocs de venin": "crocs venimeux",
    "les archites dormantes stockées": "les archites dormants stockés",
    "queue zeustrike": "queue Zeustrike",
    "module de rafale hautement explosif": "module de décharge hautement explosive",
    "remplacement de jambe artificielle compatible": "jambe artificielle compatible",
    "n’importe quel jambe": "n’importe quelle jambe",
    "n'importe quel jambe": "n'importe quelle jambe",
    "Tant que l'hôte est protégé de l'explosion, tous les alliés ou structures à proximité seront affectés.": "L’hôte est protégé de l’explosion, mais les alliés et les structures à proximité seront affectés.",
    "Tant que l’hôte est protégé de l’explosion, tous les alliés ou structures à proximité seront affectés.": "L’hôte est protégé de l’explosion, mais les alliés et les structures à proximité seront affectés.",
    "implant de talon à venin": "implant de serre à venin",
    "module de serres manuelles": "module de serre manuelle",
    "queue de coup de plasma": "queue plasmaslash",
    "Grenade IEM": "grenade IEM",
    "module de queue de frappe électrique": "module de queue PowerStrike",
    "module de corne de frappe électrique": "module de corne PowerStrike",
    "queue de frappe électrique": "queue PowerStrike",
    "corne de frappe électrique": "corne PowerStrike",
    "amas mécanique orbital": "amas mécanoïde orbital",
    "mottes de viande": "amas de viande",
    "de ultremondes": "d’ultremondes",
    "quel que soit leur appartenance": "quelle que soit leur appartenance",
    "remplacement de bras artificiel compatible": "bras artificiel compatible",
}

changed = 0
for row in rows:
    original = row["french"]
    identity = (row["def_type"], row["key"])
    if identity in EXACT:
        row["french"] = EXACT[identity]
    else:
        for old, new in REPLACEMENTS.items():
            row["french"] = row["french"].replace(old, new)
        row["french"] = re.sub(r"\bEMP\b", "IEM", row["french"])
        if "monosword" in row["english"].lower():
            row["french"] = row["french"].replace("monolame", "monosabre")
        if "plasmasword" in row["english"].lower():
            row["french"] = row["french"].replace("épée de plasma", "épée plasma")
        if "zeushammer" in row["english"].lower():
            row["french"] = row["french"].replace("marteau de Zeus", "marteau Zeus")
        if row["def_type"] == "RecipeDef" and "_RemoveFromNatural." in row["key"] and "animals" in row["sources"]:
            row["french"] = row["french"].replace(" d’une partie du corps naturelle d’un humain", " d’une partie du corps naturelle")
            row["french"] = row["french"].replace(" d'une partie du corps naturelle d'un humain", " d'une partie du corps naturelle")
    if row["french"] != original:
        changed += 1

with CATALOG.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), delimiter="\t")
    writer.writeheader()
    writer.writerows(rows)
print(f"Applied {changed} post-review convergence fixes")
