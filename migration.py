"""Consolidation de deux exports fictifs partageant les mêmes numéros clients."""
import csv
import re
import sqlite3
from collections import defaultdict
from pathlib import Path
from rapport import publier

DOSSIER = Path(__file__).resolve().parent
SOURCES = {
    "boutique.csv": ("numero", "nom", "courriel"),
    "web.csv": ("customer_id", "full_name", "email"),
}


def extraire(dossier):
    lignes = []
    for fichier, colonnes in SOURCES.items():
        with (dossier / fichier).open(encoding="utf-8-sig", newline="") as flux:
            lecteur = csv.DictReader(flux, strict=True)
            if not set(colonnes).issubset(lecteur.fieldnames or []):
                raise ValueError(f"Colonnes attendues dans {fichier} : {colonnes}")
            for ligne in lecteur:
                valeurs = [(ligne[c] or "").strip() for c in colonnes]
                numero, nom, email = valeurs
                lignes.append((fichier, lecteur.line_num, numero.upper(),
                               " ".join(nom.split()), email.lower()))
    return lignes


def trier(lignes):
    groupes = defaultdict(list)
    bilan = []
    clients = []
    for ligne in lignes:
        _, _, numero, nom, email = ligne
        if not numero or not nom:
            bilan.append((*ligne, "Champ manquant"))
        elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            bilan.append((*ligne, "Courriel invalide"))
        else:
            groupes[numero].append(ligne)

    for numero, groupe in groupes.items():
        # Comparer toutes les versions avant de choisir une fiche.
        versions = {(ligne[3], ligne[4]) for ligne in groupe}
        if len(versions) > 1:
            for ligne in groupe:
                bilan.append((*ligne, "Conflit"))
        else:
            clients.append(groupe[0][2:])
            bilan.append((*groupe[0], "Importée"))
            for ligne in groupe[1:]:
                bilan.append((*ligne, "Doublon"))
    return clients, sorted(bilan)


def migrer(dossier=DOSSIER):
    lignes = extraire(dossier / "sources")
    clients, bilan = trier(lignes)
    if not clients or len(bilan) != len(lignes):
        raise ValueError("Lot vide ou incomplet. Import annulé.")

    sortie = dossier / "resultats"
    sortie.mkdir(exist_ok=True)
    connexion = sqlite3.connect(sortie / "clients.db")
    try:
        with connexion:
            connexion.execute("""CREATE TABLE IF NOT EXISTS clients (
                numero TEXT PRIMARY KEY, nom TEXT NOT NULL, courriel TEXT NOT NULL)""")
            # Remplacement intégral de la table de démonstration, en une transaction.
            connexion.execute("DELETE FROM clients")
            connexion.executemany("INSERT INTO clients VALUES (?, ?, ?)", clients)
            total = connexion.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
            if total != len(clients):
                raise ValueError("Nombre de clients incorrect. Import annulé.")
    finally:
        connexion.close()
    publier(sortie, bilan, total)
    return bilan


if __name__ == "__main__":
    migrer()
    print("Ouvrir", DOSSIER / "resultats" / "rapport.html")
