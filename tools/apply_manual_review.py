#!/usr/bin/env python3
from __future__ import annotations

import csv
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
CATALOG = PROJECT / "catalog" / "catalog.tsv"

EXACT = {
    "botanist subpersona": "sous-persona botaniste",
    "brawler subpersona": "sous-persona bagarreur",
    "chef subpersona": "sous-persona cuisinier",
    "constructor subpersona": "sous-persona bâtisseur",
    "faunacontroller subpersona": "sous-persona contrôleur de faune",
    "mechlord subpersona": "sous-persona mécalord",
    "miner subpersona": "sous-persona mineur",
    "processor subpersona": "sous-persona processeur",
    "psywielder subpersona": "sous-persona psychiste",
    "ranger subpersona": "sous-persona tireur",
    "socialite subpersona": "sous-persona mondain",
    "surgeon subpersona": "sous-persona chirurgien",
    "assembler subpersona": "sous-persona assembleur",
    "charge LMG module": "module de fusil-mitrailleur à impulsion",
    "charge lance module": "module de lance à impulsion",
    "charge minigun module": "module de minigun à impulsion",
    "charge pistol module": "module de pistolet à impulsion",
    "charge rifle module": "module de fusil à impulsion",
    "charge rocket launcher module": "module de lance-roquettes à impulsion",
    "charge SMG module": "module de pistolet-mitrailleur à impulsion",
    "charge shotgun module": "module de fusil à pompe à impulsion",
    "charge sniper rifle module": "module de fusil de précision à impulsion",
    "cleaner work module": "module de nettoyage",
    "firefoam burst module": "module de projection de mousse anti-incendie",
    "firefoam trap deployer module": "module de déploiement de pièges à mousse anti-incendie",
    "firefoam trap capsule": "capsule de piège à mousse anti-incendie",
    "hand talon module": "module de serres manuelles",
    "jump pack module": "module de réacteur dorsal",
    "nuclear jump pack module": "module de réacteur dorsal nucléaire",
    "light SMG module": "module de pistolet-mitrailleur léger",
    "heavy SMG module": "module de pistolet-mitrailleur lourd",
    "SMG module": "module de pistolet-mitrailleur",
    "low-shield deployer module": "module de déploiement de bouclier bas",
    "orbital mech cluster module": "module d’amas mécanoïde orbital",
    "power blade module": "module de lame énergétique",
    "power claw module": "module de griffe énergétique",
    "power fang module": "module de croc énergétique",
    "power fist module": "module de poing énergétique",
    "power kick module": "module de frappe énergétique",
    "power saw module": "module de scie énergétique",
    "salvaged laser shotgun module": "module de fusil à pompe laser récupéré",
    "tailor module": "module de tailleur",
    "toxclaw module": "module de griffe toxique",
    "toxsaw module": "module de scie toxique",
}

KEY_OVERRIDES = {
    "BM_SpacerTamerWorkModule.label": "module de maîtrise animale",
    "BM_SpacerTamerWorkModule.description": "Un module de travail de maîtrise animale installé.",
    "BM_SpacerTamerWorkModule_InstallHuman.label": "installer le module de maîtrise animale",
    "BM_SpacerTamerWorkModule_InstallHuman.description": "Installe un module de maîtrise animale dans l’emplacement de travail de la partie du corps.",
    "BM_SpacerTamerWorkModule_InstallHuman.jobString": "Installation du module de maîtrise animale.",
    "BM_SpacerTamerWorkModule_InstallHuman_Implant.label": "installer le module de maîtrise animale",
    "BM_SpacerTamerWorkModule_InstallHuman_Implant.description": "Installe un module de maîtrise animale dans l’emplacement de travail de la partie du corps.",
    "BM_SpacerTamerWorkModule_InstallHuman_Implant.jobString": "Installation du module de maîtrise animale.",
    "BM_SpacerTamerWorkModule_RemoveFromNatural.label": "retirer le module de maîtrise animale",
    "BM_SpacerTamerWorkModule_RemoveFromNatural.description": "Retire le module de maîtrise animale.",
    "BM_SpacerTamerWorkModule_RemoveFromNatural.jobString": "Retrait du module de maîtrise animale.",
    "BM_SpacerTamerWorkModule_RemoveFromReplacement.label": "retirer le module de maîtrise animale",
    "BM_SpacerTamerWorkModule_RemoveFromReplacement.description": "Retire le module de maîtrise animale.",
    "BM_SpacerTamerWorkModule_RemoveFromReplacement.jobString": "Retrait du module de maîtrise animale.",
    "BM_SpacerTamerWorkModule.comps.0.tipExtra": "Travail",
    "BM_SpacerTamerWorkModule.comps.0.tipExtraYellowTitle": "Emplacement occupé :",
}

TYPE_KEY_OVERRIDES = {
    ("Keyed", "BM_AltJumpPack_Label"): "Correction du module de réacteur dorsal",
    (
        "Keyed",
        "BM_AltJumpPack_ToolTip",
    ): "Certaines personnes rencontrent un problème avec les modules de réacteur dorsal : les personnages bondissent automatiquement vers les ennemis sans en recevoir l’ordre. Lorsque ce réglage est activé, il corrige ce problème en remplaçant le VERBE de saut par une CAPACITÉ de saut. \\n\\nIMPORTANT : pour éviter les erreurs lors de l’activation de ce réglage :\\n\\n1. Chargez votre sauvegarde et retirez les modules de réacteur dorsal de tous les personnages qui en disposent.\\n\\n2. Créez une nouvelle sauvegarde, puis relancez le jeu [le jeu, pas la sauvegarde].\\n\\n3. Chargez la sauvegarde et réinstallez les modules de réacteur dorsal.\\n\\n\\nCe changement provoquant des erreurs lorsque des personnages possèdent déjà ces modules dans une sauvegarde, ce réglage sert de solution temporaire. Il sera intégré définitivement avec la version 1.7.",
    ("Keyed", "BM_Omnimodularity_Label"): "TOUTES les prothèses sont modulaires",
    (
        "Keyed",
        "BM_Omnimodularity_ToolTip",
    ): "Lorsque ce réglage est activé, toutes les prothèses remplaçant une partie du corps deviennent modulaires. Cela ne devrait pas provoquer d’erreurs, mais peut produire des combinaisons déséquilibrées. Parfait pour ceux qui veulent offrir des jambes de bois modulaires à leurs colons.\\n\\nCe réglage nécessite un redémarrage du jeu pour prendre effet.",
    ("Keyed", "BM_ResetToDefault"): "Réinitialiser les paramètres du mod",
    ("Keyed", "BM_ResetToDefault_Tooltip"): "Rétablit les valeurs par défaut des paramètres de ce mod.",
    ("Keyed", "BM_SubcoreSyncRateMultiplier_Label"): "Vitesse de synchronisation des sous-cœurs",
    (
        "Keyed",
        "BM_SubcoreSyncRateMultiplier_Tooltip",
    ): "Modifie la vitesse à laquelle les implants cérébraux de sous-persona améliorent leurs caractéristiques. Avec la valeur par défaut de 1, le processus prend 500 jours en jeu. Une valeur plus élevée accélère la progression.",
    ("Keyed", "BM_UnBuyableModules_Label"): "Modules indisponibles chez les marchands",
    (
        "Keyed",
        "BM_UnBuyableModules_ToolTip",
    ): "Empêche complètement les marchands de proposer et de vendre des modules bioniques. Activez ce réglage si les modules encombrent trop la sélection d’objets des marchands.\\n\\nCe réglage nécessite un redémarrage du jeu pour prendre effet.",
    (
        "ThingDef",
        "BM_SpacerTamerWorkModule.description",
    ): "Un dispositif de haute technologie pouvant être installé dans un œil ou une prothèse oculaire artificielle compatible. Ce modèle analyse rapidement la santé et le comportement des animaux, puis transmet les données à l’utilisateur par une interface discrète. Il peut également émettre des signaux lumineux et afficher sur l’œil des motifs auxquels la plupart des espèces animales peuvent être dressées à réagir.",
    (
        "ThingDef",
        "BM_SpacerTamerWorkModule.comps.0.tipExtraYellowTitle",
    ): "Occupe l’emplacement :",
}


def normalize(english: str, french: str) -> str:
    if english in EXACT:
        return EXACT[english]
    replacements = {
        "sous-personnage": "sous-persona",
        "personnage secondaire": "sous-persona",
        "sous-personne": "sous-persona",
        "klaxon": "corne",
        "pack de saut": "réacteur dorsal",
        "mousse de feu": "mousse anti-incendie",
        "mousse firefoam": "mousse anti-incendie",
        "mousse réfractaire": "mousse anti-incendie",
        "fusil de cryptographie": "cryptofusil",
        "fusil à pompe cryptographique": "cryptofusil à pompe",
        "tourelle cryptographique": "tourelle crypto",
        "tissage cryptographique": "tissage crypto",
        "scie cryptographique": "cryptoscie",
        "ralentissement de la cryptographie": "ralentissement crypto",
        "composants d’armes cryptographiques": "composants d’armes crypto",
        "composants d'armes cryptographiques": "composants d'armes crypto",
        "cryptoaxe": "hache crypto",
        "épée mono": "monolame",
        "medprojector": "projecteur médical",
        "body modder": "adepte des modifications corporelles",
        "high-tech": "de haute technologie",
        "module de support": "module de soutien",
        "les pions": "les personnages",
        "un pion": "un personnage",
        "des pions": "des personnages",
    }
    for old, new in replacements.items():
        french = french.replace(old, new).replace(old.capitalize(), new.capitalize())
    if "toxclaw" in english.lower():
        french = french.replace("toxicomanie", "toxique")
    if "toxsaw" in english.lower():
        french = french.replace("scie à métaux", "scie toxique")
    return french


def main():
    rows = list(csv.DictReader(CATALOG.open(encoding="utf-8"), delimiter="\t"))
    changed = 0
    for row in rows:
        original = row["french"]
        row["french"] = TYPE_KEY_OVERRIDES.get(
            (row["def_type"], row["key"]),
            KEY_OVERRIDES.get(row["key"], normalize(row["english"], original)),
        )
        if row["french"] != original:
            changed += 1
    with CATALOG.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Manual terminology review changed {changed} catalog rows")


if __name__ == "__main__":
    main()
