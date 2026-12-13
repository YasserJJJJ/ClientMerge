import shutil
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from migration import DOSSIER, migrer, trier


class TestMigration(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        shutil.copytree(DOSSIER / "sources", self.base / "sources")

    def numeros(self):
        with closing(sqlite3.connect(self.base / "resultats/clients.db")) as db:
            return sorted(r[0] for r in db.execute("SELECT numero FROM clients"))

    def test_bilan(self):
        bilan = migrer(self.base)
        self.assertEqual(len(bilan), 12)
        self.assertEqual(self.numeros(), "C01 C02 C04 C06 C07 C08 C09 C10".split())
        self.assertEqual([r[-1] for r in bilan if r[2] == "C01"], ["Importée", "Doublon"])
        self.assertEqual([r[-1] for r in bilan if r[2] == "C03"], ["Conflit"] * 2)
        self.assertIn("Courriel invalide", [r[-1] for r in bilan])

    def test_relance(self):
        migrer(self.base)
        avant = self.numeros()
        migrer(self.base)
        self.assertEqual(self.numeros(), avant)

    def test_corrections(self):
        for fichier, ancien, nouveau in [
            ("web.csv", "chen@", "luc@"), ("boutique.csv", "noe.", "noe@")
        ]:
            chemin = self.base / "sources" / fichier
            chemin.write_text(chemin.read_text(encoding="utf8").replace(ancien, nouveau),
                               encoding="utf8")
        bilan = migrer(self.base)
        self.assertEqual(len(self.numeros()), 10)
        self.assertEqual(sum(r[-1] == "Doublon" for r in bilan), 2)

    def test_champ_manquant(self):
        clients, bilan = trier([("web.csv", 2, "", "Sam", "sam@example.org")])
        self.assertFalse(clients)
        self.assertEqual(bilan[0][-1], "Champ manquant")

    def test_source_incorrecte(self):
        migrer(self.base)
        (self.base / "sources/web.csv").write_text("autre_colonne")
        with self.assertRaises(ValueError):
            migrer(self.base)
        self.assertEqual(len(self.numeros()), 8)
