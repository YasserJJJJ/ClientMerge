"""Présentation du journal de migration, sans dépendances externes."""
from html import escape

def publier(sortie, bilan, total):
    doublons = sum(ligne[-1] == "Doublon" for ligne in bilan)
    revoir = len(bilan) - total - doublons
    cartes = [(len(bilan), "Lignes sources"), (total, "Clients importés"),
              (doublons, "Doublons écartés"), (revoir, "Lignes à vérifier")]
    indicateurs = "".join(f"<div><b>{n}</b>{titre}</div>" for n, titre in cartes)
    lignes = ""
    for *champs, statut in bilan:
        couleur = {"Importée": "ok", "Doublon": "double"}.get(statut, "alerte")
        valeurs = "".join(f"<td>{escape(str(c))}</td>" for c in champs)
        lignes += f'<tr>{valeurs}<td><span class="{couleur}">{statut}</span></td></tr>'
    page = f"""<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ClientMerge | Journal de migration</title>
<style>
body{{background:#f3f6fa;color:#172e47;font:15px system-ui;margin:5% auto;padding:0 4%;max-width:1020px}}
strong{{letter-spacing:2px;color:#00675c}} h1{{font-size:clamp(26px,4vw,42px);margin:12px 0}}
section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:12px;margin:28px 0}}
div,article{{background:white;border:1px solid #dae3ec;border-radius:12px;padding:18px}}
b{{display:block;font-size:32px}}div:last-child b{{color:#a3410d}}article{{overflow:auto;padding:0}}
table{{border-collapse:collapse;width:100%;white-space:nowrap;text-align:left;font-size:14px}}
td,th{{padding:12px;border-bottom:1px solid #e6ebef}}th{{background:#172e47;color:white}}
span{{padding:4px 9px;border-radius:6px;font-weight:600;font-size:13px}}
.ok{{background:#dcf6ef;color:#07594b}}.alerte{{background:#ffecd8;color:#843305}}
.double{{background:#e3ecff;color:#284d90}}p{{line-height:1.6}}
</style><strong>CLIENTMERGE　/　DÉMO</strong><h1>Migration des fiches clients</h1>
<p>Boutique et site web · Données fictives · Valeurs après nettoyage</p>
<section>{indicateurs}</section>
<article><table><thead><tr><th>Source</th><th>Ligne</th><th>Nº</th><th>Nom</th>
<th>Courriel</th><th>Décision</th></tr></thead><tbody>{lignes}</tbody></table></article>
<p><b style="font-size:16px">Suivi avant validation finale</b>
Pour chaque conflit, confirmer la bonne version auprès de la boutique. Corriger les champs
invalides dans les sources, puis relancer la migration. Une ligne en double reste traçable ici.</p></html>"""
    (sortie / "rapport.html").write_text(page, encoding="utf-8")
