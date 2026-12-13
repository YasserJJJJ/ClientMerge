# ClientMerge · Migration de fiches clients

Une boutique fictive veut réunir les contacts du magasin et de son site web dans une base SQLite. Avant de remettre la liste au service client, il faut pouvoir justifier chaque fiche absente de la base.

## Exécution sur macOS ou Linux

Ouvre le dossier ClientMerge dans VS Code et lance un terminal intégré à la racine du projet. Python 3.9 ou plus suffit, sans installation de paquet. Le script crée le dossier `resultats` et génère la base SQLite et le rapport HTML.

```bash
python3 migration.py
open resultats/rapport.html  # Sous Linux, utiliser xdg-open
python3 -m unittest -v
```

Le fichier resultats/clients.db contient la table clients. Le rapport HTML indique la source, le numéro de ligne et la décision pour chacune des 12 lignes. Pour consulter les fiches retenues sur Mac, utilise aussi cette commande si sqlite3 est installé.

```bash
sqlite3 -header -column resultats/clients.db "SELECT * FROM clients ORDER BY numero"
```

## Règles convenues pour la simulation

Les deux systèmes partagent un numéro client stable. Les colonnes ont des noms différents.

| Boutique | Web | Cible SQLite | Nettoyage |
|---|---|---|---|
| numero | customer_id | numero | Majuscules et retrait des espaces aux extrémités |
| nom | full_name | nom | Espaces superflus retirés |
| courriel | email | courriel | Minuscules et retrait des espaces aux extrémités |

Dans migration.py, extraire lit les deux CSV et applique ce tableau. trier écarte les lignes incomplètes et vérifie sommairement le format des courriels. Elle regroupe ensuite les lignes valides par numéro. Si le nom et le courriel concordent, une seule copie suffit. Si les versions divergent, toutes les versions valides du groupe attendent une vérification. Un contact valide peut être retenu si son autre version est invalide.

migrer remplace le contenu de la table de démo dans une transaction SQLite. La clé primaire interdit deux lignes pour le même numéro. Le programme vérifie le nombre de fiches en base avant de valider la transaction. rapport.py ne gère que la présentation.

## Vérification et exercice

| Cas | Décision | Pourquoi |
|---|---|---|
| C01 | Une copie retenue | Les différences de casse du numéro et du courriel disparaissent après nettoyage. |
| C03 | Deux lignes à vérifier | Deux adresses différentes, sans date ni source prioritaire. |
| C05 | Une ligne à corriger | Il manque le @. |

Bilan initial de 12 lignes = 8 importées + 1 doublon + 3 à vérifier. Les trois lignes à vérifier concernent deux clients.

1. Dans sources/boutique.csv, remplace noe.example.org par noe@example.org. Relance le script et actualise le rapport. Tu obtiens 9 clients.
2. Suppose que la boutique a confirmé luc@example.org pour C03. Dans sources/web.csv, remplace chen@example.org par luc@example.org. Relance le script. Tu obtiens 10 clients, 2 doublons et 0 ligne à vérifier.
3. Relance une dernière fois. Le total reste à 10. Rétablis les deux valeurs initiales et relance le script pour retrouver la démo de départ. Les tests utilisent les fichiers initiaux et font leurs modifications sur des copies temporaires.

## Limites

Utiliser seulement les données fictives de cette démo. Chaque import réussi remplace toute la table clients et le rapport précédent. Les deux exports doivent donc être complets. Une ligne retirée des sources disparaît de la cible. Le contrôle du courriel ne vérifie ni son existence ni son propriétaire. Si les systèmes ne partagent pas le même identifiant, il faut d'abord établir une correspondance validée. Pour un vrai déploiement, conserver une sauvegarde, limiter l’accès aux coordonnées et faire valider les écarts avant remplacement.
