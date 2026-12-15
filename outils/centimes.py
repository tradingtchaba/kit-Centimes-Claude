# -*- coding: utf-8 -*-
"""Trois stratégies de petits paris sur les marchés courts de Polymarket, avec de l'argent FICTIF.

  presque_sur : acheter à 98 centimes ou plus ce qui est presque gagné
  explosif    : acheter à 15 centimes ou moins ce qui peut se retourner
  arbitrage   : acheter les DEUX côtés quand leur somme, frais compris, coûte moins de 1 dollar

Usage : python outils/centimes.py               -> un passage : cherche les trois occasions en ce moment
        python outils/centimes.py etude 120     -> rejoue les deux premières stratégies sur les 120 derniers marchés terminés de chaque crypto
        python outils/centimes.py veille 60     -> tourne pendant 60 minutes (0 = jusqu'à ce que tu fermes la fenêtre)
Les prix sont vrais, l'argent ne l'est pas. Aucun pari réel n'est passé.
"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor

import donnees as d

NOMS = {'presque_sur': 'Presque sûr (98 c et plus)', 'explosif': 'Explosif (15 c et moins)', 'arbitrage': 'Arbitrage (les deux côtés)'}


def chercher(m, cfg):
    """les occasions d'un marché, stratégie par stratégie"""
    R, reste, out = cfg['regles'], m['fin'] - time.time(), []
    if reste < 5:
        return out
    V = [d.carnet(j)[0] for j in m['jetons']]
    base = dict(marche=m['nom'], crypto=m['actif'].upper(), minutes=m['minutes'], reste_s=int(reste), fin=m['fin'], taux=m['taux'], minimum=m['minimum'])
    for cote, nom in enumerate(('MONTE', 'DESCEND')):
        if not V[cote]:
            continue
        p, q = V[cote][0]
        necessaire = p + m['taux'] * p * (1 - p)                # part de paris à gagner pour seulement rentrer dans ses frais
        x = dict(base, cote=cote, nom=nom, prix=p, parts_en_vente=round(q), reussite_necessaire_pct=round(necessaire * 100, 2))
        if R['presque_sur_min'] <= p <= R['presque_sur_max'] and reste <= R['presque_sur_reste_max_s']:
            out.append(dict(x, strategie='presque_sur', gain_si_gagne_pct=round((1 / necessaire - 1) * 100, 2)))
        if R['explosif_min'] <= p <= R['explosif_max'] and reste >= R['explosif_reste_min_s']:
            out.append(dict(x, strategie='explosif', gain_si_gagne_pct=round((1 / necessaire - 1) * 100)))
    if V[0] and V[1]:
        (a, qa), (b, qb) = V[0][0], V[1][0]
        total = a + b + m['taux'] * (a * (1 - a) + b * (1 - b))
        base.update(somme=round(a + b, 4), cout_total=round(total, 4), prix=a, prix_autre=b, parts_en_vente=round(min(qa, qb)))
        out.append(dict(base, strategie='arbitrage', cote=None, nom='LES DEUX', ecart_centimes=round((1 - total) * 100, 2), occasion=total <= 1 - R['arbitrage_min']))
    return out


def parier(P, x, cfg, libre):
    """note un pari fictif. Une stratégie ne parie qu'une fois par marché."""
    if any(p['marche'] == x['marche'] and p['strategie'] == x['strategie'] for p in P):
        return False
    paires = [(0, x['prix']), (1, x['prix_autre'])] if x['strategie'] == 'arbitrage' else [(x['cote'], x['prix'])]
    unite = sum(p + x['taux'] * p * (1 - p) for _, p in paires)
    parts = max(cfg['mise_fictive'] / unite, x['minimum'])
    if parts > x['parts_en_vente'] or parts * unite > libre:
        return False
    for cote, p in paires:
        frais = parts * x['taux'] * p * (1 - p)
        P.append(dict(t=round(time.time()), strategie=x['strategie'], marche=x['marche'], cote=cote, nom=('MONTE', 'DESCEND')[cote], fin=x['fin'], prix=p, parts=round(parts, 4), frais=round(frais, 4), cout=round(parts * p + frais, 4)))
    return True


def passage(cfg, ecrire=True):
    P = d.charger('paris.json', [])
    try:
        d.regler(P)
    except Exception:
        pass
    M = list(d.marches([d.adresse(a, n) for a in cfg['cryptos'] for n in cfg['durees_minutes']]).values())
    with ThreadPoolExecutor(6) as pool:
        X = []
        for f in [pool.submit(chercher, m, cfg) for m in M]:
            try:
                X += f.result()
            except Exception:
                continue
    B = d.bilan(P, cfg['capital_fictif'])
    for x in X:
        if x.get('occasion', True):
            x['note'] = parier(P, x, cfg, B['libre']) if ecrire else False
            B = d.bilan(P, cfg['capital_fictif'])
    if ecrire:
        d.sauver('paris.json', P)
    S = {s: d.bilan([p for p in P if p['strategie'] == s], 0) for s in NOMS}
    with open(d.os.path.join(d.ICI, 'terminal.html'), 'w', encoding='utf-8') as f:
        f.write(ecran(M, X, P, B, S, cfg))
    return M, X, P, B, S


def ecran(M, X, P, B, S, cfg):
    e, a = d.e, d.argent
    c = ''
    for s, nom in NOMS.items():
        b, L = S[s], ''
        for x in sorted((x for x in X if x['strategie'] == s), key=lambda x: -x.get('ecart_centimes', 0))[:6]:
            if s == 'arbitrage':
                L += f'<tr><td>{x["crypto"]} {x["minutes"]} min</td><td>{x["somme"] * 100:.1f} c</td><td class="{"h" if x["occasion"] else "b"}">{x["ecart_centimes"]:+.2f} c</td></tr>'
            else:
                L += f'<tr><td>{x["crypto"]} {x["minutes"]} min {x["nom"].lower()}</td><td class="n">{x["prix"] * 100:.1f} c</td><td class="n">{x["reussite_necessaire_pct"]} %</td></tr>'
        tete = '<th>Marché</th><th>Les deux</th><th>Après frais</th>' if s == 'arbitrage' else '<th>Marché</th><th>Prix</th><th>À gagner pour être à zéro</th>'
        c += (f'<section><h2>{e(nom)}</h2><p class="g">{b["paris_finis"]} réglés' + ((f' · réussite {b["reussite_pct"]} % · nécessaire {b["reussite_necessaire_pct"]} %' if b["paris_finis"] else '') if s != 'arbitrage' else ' (un des deux côtés perd toujours)') + '</p>'
              f'<p class="{"h" if b["resultat"] >= 0 else "b"}" style="font-size:24px">{a(b["resultat"], True)}</p><table><tr>{tete}</tr>{L or "<tr><td colspan=3 class=g>Rien en ce moment</td></tr>"}</table></section>')
    c += f'<section class="large"><h2>Le compte fictif</h2>{d.courbe(P, B["depart"])}</section>'
    L = ''.join(f'<tr><td>{time.strftime("%d/%m %H:%M", time.localtime(p["t"]))}</td><td>{e(NOMS[p["strategie"]].split(" (")[0])}</td><td>{p["marche"].split("-")[0].upper()} {p["nom"].lower()}</td><td>{p["prix"] * 100:.1f} c</td>'
                f'<td class="{"g" if p.get("gagne") is None else "h" if p["gagne"] else "b"}">{"en cours" if p.get("gagne") is None else a(p["resultat"], True)}</td></tr>' for p in P[::-1][:15])
    c += f'<section class="large"><h2>Les derniers paris fictifs</h2><table><tr><th>Heure</th><th>Stratégie</th><th>Marché</th><th>Prix</th><th>Résultat</th></tr>{L or "<tr><td colspan=5 class=g>Aucun pour le moment</td></tr>"}</table></section>'
    return d.page(cfg['titre'], [('compte fictif', a(B['capital']), 'h' if B['resultat'] >= 0 else 'b'), ('paris réglés', B['paris_finis'], ''), ('en cours', B['paris_en_cours'], ''), ('frais payés', a(B['frais_payes']), '')], c)


def fourchette(g, n):
    """où se trouve la vraie réussite, à 95 % (méthode de Wilson : reste juste même avec 100 % de réussite)"""
    if not n:
        return 0.0, 1.0
    z, p = 1.96, g / n
    c, e = (p + z * z / 2 / n) / (1 + z * z / n), z * (p * (1 - p) / n + z * z / 4 / n / n) ** 0.5 / (1 + z * z / n)
    return c - e, min(c + e, 1.0)


def etude(cfg, combien):
    """que se serait-il passé sur les marchés déjà terminés ? (prix relevés chaque minute, plus 1 centime : on paie toujours un peu plus cher)"""
    R, noms = cfg['regles'], [d.adresse(a, n, i) for a in cfg['cryptos'] for n in cfg['durees_minutes'] for i in range(2, combien + 2)]
    M = [m for m in d.marches(noms).values() if m['gagnant'] is not None]

    def un(m):
        H = d.lire(f"{d.DATA}/prices-history?token_id={m['jetons'][0]}&start={m['debut']}&end={m['fin']}&bucket_seconds=60").get('data') or []
        out = {}
        for x in H:
            reste = m['fin'] - x['timestamp']
            for cote, p in ((0, x['price']), (1, 1 - x['price'])):
                p = min(p + R['glissement_etude'], 0.999)
                s = ('presque_sur' if R['presque_sur_min'] <= p <= R['presque_sur_max'] and 0 < reste <= R['presque_sur_reste_max_s'] else
                     'explosif' if R['explosif_min'] <= p <= R['explosif_max'] and reste >= R['explosif_reste_min_s'] else None)
                if s and s not in out:                          # une seule entrée par marché et par stratégie, comme dans le terminal
                    out[s] = (p + m['taux'] * p * (1 - p), int(m['gagnant'] == cote))
        return out
    T, rates = {s: [] for s in ('presque_sur', 'explosif')}, 0
    with ThreadPoolExecutor(8) as pool:
        for f in [pool.submit(un, m) for m in M]:
            try:
                for s, v in f.result().items():
                    T[s].append(v)
            except Exception:
                rates += 1
    out = {}
    for s, L in T.items():
        n = len(L)
        g = sum(x[1] for x in L)
        c = sum(x[0] for x in L)
        bas, haut = fourchette(g, n)
        besoin = c / n if n else 0
        out[s] = dict(nom=NOMS[s], paris=n, gagnes=g, reussite_pct=round(100 * g / n, 1) if n else None, reussite_necessaire_pct=round(100 * c / n, 1) if n else None,
                      vraie_reussite_entre_pct=[round(bas * 100, 1), round(haut * 100, 1)],
                      conclusion=('trop peu de paris pour conclure' if n < 100 else 'gagnant sur cette période' if bas > besoin else 'perdant sur cette période' if haut < besoin else 'aucun avantage prouvé'),
                      gains_pour_rembourser_une_perte=round(besoin / (1 - besoin)) if n and besoin < 1 else None, resultat_pour_100_dollars_mises=round((g - c) / c * 100, 2) if c else None)
    r = dict(fait_le=time.strftime('%Y-%m-%d %H:%M'), marches_etudies=len(M), marches_illisibles=rates, cryptos=cfg['cryptos'], resultats=out,
             arbitrage="impossible à étudier dans le passé : l'historique ne garde pas le carnet. Seul le terminal en direct le mesure.",
             a_savoir="Prix relevés une fois par minute, plus 1 centime. C'est une estimation. Une réussite de 100 % sur quelques centaines de paris ne prouve rien : une seule perte efface des centaines de petits gains.")
    d.sauver('etude.json', r)
    return r


def veille(cfg, minutes):
    fin = time.time() + minutes * 60 if minutes else float('inf')
    print('Le terminal tourne. Ouvre terminal.html dans ton navigateur.' + (' Ferme cette fenêtre pour arrêter.' if not minutes else ''), flush=True)
    while time.time() < fin:
        d.sauver('veille.json', dict(t=time.time()))
        try:
            M, X, P, B, S = passage(cfg)
            print(f"{time.strftime('%H:%M:%S')} | compte fictif {B['capital']} $ | {B['paris_finis']} réglés, {B['paris_en_cours']} en cours | " + ', '.join(f"{s} {S[s]['resultat']:+.2f} $" for s in S), flush=True)
        except Exception as x:
            print(f"{time.strftime('%H:%M:%S')} | la source ne répond pas, nouvel essai dans un instant ({str(x)[:80]})", flush=True)
        time.sleep(cfg['pause_secondes'])
    d.sauver('veille.json', dict(t=0))


def main():
    cfg, a = d.config(), sys.argv[1:]
    try:
        if a and a[0] == 'veille':
            if d.veille_active():
                print(json.dumps(dict(erreur='Le terminal tourne déjà dans une autre fenêtre'), ensure_ascii=False))
                return
            return veille(cfg, float(a[1]) if len(a) > 1 else 60)
        if a and a[0] == 'etude':
            print(json.dumps(etude(cfg, min(max(int(a[1]) if len(a) > 1 else 60, 10), 300)), ensure_ascii=False, indent=1))
            return
        M, X, P, B, S = passage(cfg, ecrire=not d.veille_active())
    except Exception as x:
        print(json.dumps(dict(erreur='Polymarket ne répond pas, réessaie dans une minute', detail=str(x)[:150]), ensure_ascii=False))
        return
    court = lambda x: {k: v for k, v in x.items() if k not in ('cote', 'taux', 'minimum', 'fin')}
    print(json.dumps(dict(genere_utc=time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()), source='Polymarket (données publiques)', avertissement='Argent FICTIF. Aucun pari réel.', marches_lus=len(M),
                          occasions={s: [court(x) for x in X if x['strategie'] == s] for s in NOMS}, compte_fictif=B, par_strategie=S, derniere_etude=d.charger('etude.json', None), page='terminal.html'), ensure_ascii=False, indent=1))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        main()
    except KeyboardInterrupt:
        pass
