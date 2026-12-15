# -*- coding: utf-8 -*-
"""Lit les données publiques de Polymarket et du Bitcoin, et tient un carnet de paris FICTIFS.

Sans clé, sans compte, sans portefeuille. Ce fichier LIT seulement : aucun pari réel n'est possible.
"""
import gzip, html, json, math, os, statistics, time, urllib.error, urllib.request

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOURNAL = os.path.join(ICI, 'journal')
GAMMA, CLOB, DATA = 'https://gamma-api.polymarket.com', 'https://clob.polymarket.com', 'https://data-api.polymarket.com/v2'
PAIRES = {'btc': ('BTCUSDT', 'BTC-USD'), 'eth': ('ETHUSDT', 'ETH-USD'), 'sol': ('SOLUSDT', 'SOL-USD'), 'xrp': ('XRPUSDT', 'XRP-USD')}

ERREUR = 0.0004     # notre prix n'est pas exactement celui qui règle le marché : on garde 0,04 % de doute


def config():
    for nom in ('config.json', 'config.exemple.json'):
        p = os.path.join(ICI, nom)
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                return json.load(f)
    raise SystemExit('config.exemple.json est introuvable')


def lire(url, essais=3, attente=15):
    q = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (kit tradingtchaba)', 'Accept': 'application/json', 'Accept-Encoding': 'gzip'})
    for n in range(essais):
        try:
            with urllib.request.urlopen(q, timeout=attente) as r:
                b = r.read()
                return json.loads(gzip.decompress(b) if r.headers.get('Content-Encoding') == 'gzip' else b)
        except Exception as e:
            if n == essais - 1 or isinstance(e, urllib.error.HTTPError) and e.code in (400, 404, 410):
                raise
            time.sleep(1.5 * (n + 1))


def nombre(x, defaut=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return defaut


# ---------- les marchés « monte ou descend »

def adresse(actif, minutes, recul=0, t=None):
    """le nom du marché en cours (recul=0), ou d'un marché passé (recul=1, 2, 3...)"""
    pas = minutes * 60
    return f'{actif}-updown-{minutes}m-{int((t or time.time()) // pas * pas) - recul * pas}'


def marches(noms):
    """lit plusieurs marchés par leur nom. Renvoie {nom: marché}"""
    out = {}
    for i in range(0, len(noms), 40):
        for e in lire(f'{GAMMA}/events?limit=50&' + '&'.join('slug=' + n for n in noms[i:i + 40])):
            m = (e.get('markets') or [None])[0]
            if not m or not m.get('clobTokenIds'):
                continue
            actif, _, duree, debut = e['slug'].split('-')
            prix = [nombre(x, 0) for x in json.loads(m.get('outcomePrices') or '[0,0]')]
            fini = bool(m.get('closed')) and max(prix) == 1
            meta = e.get('eventMetadata') or {}
            out[e['slug']] = dict(nom=e['slug'], actif=actif, minutes=int(duree[:-1]), debut=int(debut), fin=int(debut) + int(duree[:-1]) * 60,
                                  jetons=json.loads(m['clobTokenIds']), condition=m['conditionId'],
                                  taux=nombre((m.get('feeSchedule') or {}).get('rate'), 0.05) if m.get('feesEnabled') else 0.0, minimum=nombre(m.get('orderMinSize'), 5),
                                  gagnant=prix.index(1) if fini else None, reference=nombre(meta.get('priceToBeat')))
    return out


def carnet(jeton):
    """(vendeurs du moins cher au plus cher, acheteurs du plus offrant au moins offrant) : [(prix, parts)]"""
    b = lire(f'{CLOB}/book?token_id={jeton}')
    L = lambda k: [(float(x['price']), float(x['size'])) for x in b.get(k) or []]
    return sorted(L('asks')), sorted(L('bids'), reverse=True)


def remplir(vendeurs, dollars, taux, prix_max=1.0):
    """achète pour `dollars` en montant dans le carnet, comme un vrai ordre immédiat. Frais officiels : parts x taux x p x (1 - p)"""
    parts = cout = frais = 0.0
    for p, q in vendeurs:
        if p > prix_max:
            break
        unite = p + taux * p * (1 - p)
        n = min(q, (dollars - cout - frais) / unite)
        if n <= 1e-9:
            break
        parts += n
        cout += n * p
        frais += n * taux * p * (1 - p)
    return dict(parts=parts, prix=cout / parts, frais=frais, cout=cout + frais) if parts else None


# ---------- le prix de la crypto

def bougies(actif, combien=120):
    """bougies d'une minute [(début, ouverture, haut, bas, clôture)], de la plus ancienne à la plus récente"""
    binance, coinbase = PAIRES[actif]
    try:
        return [(int(x[0]) // 1000, *map(float, x[1:5])) for x in lire(f'https://api.binance.com/api/v3/klines?symbol={binance}&interval=1m&limit={combien}', essais=2)]
    except Exception:
        L = lire(f'https://api.exchange.coinbase.com/products/{coinbase}/candles?granularity=60')
        return sorted((int(x[0]), float(x[3]), float(x[2]), float(x[1]), float(x[4])) for x in L)[-combien:]


def cloche(x):
    return (1 + math.erf(x / math.sqrt(2))) / 2


def situation(B, m, t=None):
    """où en est la crypto depuis le départ du marché, et la chance qu'elle finisse au-dessus"""
    t = t or time.time()
    avant = [b for b in B if b[0] < m['debut']]
    if len(avant) < 1 or len(B) < 40:
        return None
    moyenne = lambda b: sum(b[1:5]) / 4
    depart = moyenne(avant[-1])                                 # le marché se règle sur une moyenne d'une minute
    prix = B[-1][4]
    R = [math.log(b[4] / a[4]) for a, b in zip(B[-91:-1], B[-90:])]
    agitation = max(statistics.pstdev(R), 1e-6)                 # mouvement typique d'une minute
    reste = max(m['fin'] - t, 1) / 60
    ecart = math.log(prix / depart)
    # la fin est elle aussi une moyenne d'une minute : elle bouge un peu moins qu'un prix instantané
    return dict(depart=depart, prix=prix, ecart_pct=ecart * 100, agitation_pct=agitation * 100, reste_s=int(m['fin'] - t),
                chance_hausse=min(max(cloche(ecart / math.hypot(agitation * math.sqrt(max(reste - 0.67, 0.05)), ERREUR)), 0.001), 0.999))


# ---------- le carnet de paris fictifs

def charger(nom, defaut):
    try:
        with open(os.path.join(JOURNAL, nom), encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return defaut


def sauver(nom, x):
    os.makedirs(JOURNAL, exist_ok=True)
    p = os.path.join(JOURNAL, nom)
    with open(p + '.tmp', 'w', encoding='utf-8') as f:
        if isinstance(x, str):
            f.write(x)
        else:
            json.dump(x, f, ensure_ascii=False)
    for n in range(5):
        try:
            return os.replace(p + '.tmp', p)
        except PermissionError:                                 # Windows : le fichier est ouvert ailleurs une seconde
            time.sleep(0.3)


def regler(P):
    """donne le vrai résultat aux paris finis"""
    attente = sorted({p['marche'] for p in P if p.get('gagne') is None and p['fin'] < time.time() - 20})
    if attente:
        M = marches(attente)
        for p in P:
            m = M.get(p['marche'])
            if p.get('gagne') is None and m and m['gagnant'] is not None:
                p['gagne'] = int(m['gagnant'] == p['cote'])
                p['resultat'] = round(p['parts'] * p['gagne'] - p['cout'], 4)
    return P


def bilan(P, depart):
    F = [p for p in P if p.get('gagne') is not None]
    ouvert = sum(p['cout'] for p in P if p.get('gagne') is None)
    gain = sum(p['resultat'] for p in F)
    return dict(depart=depart, capital=round(depart + gain, 2), libre=round(depart + gain - ouvert, 2), paris_finis=len(F), paris_en_cours=len(P) - len(F),
                gagnes=sum(p['gagne'] for p in F), reussite_pct=round(100 * sum(p['gagne'] for p in F) / len(F), 1) if F else None,
                reussite_necessaire_pct=round(100 * sum(p['cout'] / p['parts'] for p in F) / len(F), 1) if F else None,
                resultat=round(gain, 2), frais_payes=round(sum(p['frais'] for p in P), 2))


def veille_active():
    """vrai si une autre fenêtre fait déjà tourner le terminal"""
    return time.time() - charger('veille.json', {}).get('t', 0) < 90


# ---------- la page à ouvrir dans le navigateur

STYLE = '''*{box-sizing:border-box;margin:0}body{background:#070b18;background-image:radial-gradient(#1a2444 1px,transparent 1px);background-size:22px 22px;color:#e9eefc;font:15px/1.45 "Segoe UI",system-ui,sans-serif;padding:26px;max-width:1280px;margin:auto}
header{display:flex;flex-wrap:wrap;gap:14px 34px;align-items:end;margin-bottom:20px}h1{font-size:34px;line-height:1.1;margin-right:auto}header div{color:#9fb0da;font-size:13px}header b{display:block;font-size:30px;line-height:1.1;color:#e9eefc}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}section{background:#0e1530;border:1px solid #223058;border-radius:14px;padding:16px;overflow-x:auto}section.large{grid-column:1/-1}h2{font-size:18px;margin-bottom:8px}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:6px 8px;text-align:left;border-bottom:1px solid #1b274c;font-weight:400}th{color:#9fb0da;font-size:13px}td.n{white-space:nowrap}.h,header b.h{color:#2ee59d}.b,header b.b{color:#ff7a8a}.g{color:#9fb0da}
.barre{height:8px;background:#1b274c;border-radius:4px;overflow:hidden;margin:8px 0}.barre i{display:block;height:100%;background:#2ee59d}svg{width:100%;height:150px;display:block}footer{margin-top:18px;color:#9fb0da;font-size:13px}.stop{background:#3a1420;border-color:#ff7a8a}'''
e = lambda x: html.escape(str(x))


def argent(x, signe=False):
    return (f'{x:+,.2f}' if signe else f'{x:,.2f}').replace(',', ' ').replace('.', ',') + ' $'


def courbe(P, depart):
    """le compte fictif, pari après pari"""
    v = [depart]
    for p in sorted((p for p in P if p.get('gagne') is not None), key=lambda p: p['fin']):
        v.append(v[-1] + p['resultat'])
    if len(v) < 3:
        return '<p class="g">La courbe apparaît après quelques paris réglés.</p>'
    bas, haut = min(v), max(v)
    y = lambda x: 140 - (x - bas) / ((haut - bas) or 1) * 130
    pts = ' '.join(f'{i / (len(v) - 1) * 600:.1f},{y(x):.1f}' for i, x in enumerate(v))
    c = '#2ee59d' if v[-1] >= depart else '#ff7a8a'
    return f'<svg viewBox="0 0 600 150" preserveAspectRatio="none"><line x1="0" x2="600" y1="{y(depart):.1f}" y2="{y(depart):.1f}" stroke="#4a5b8c" stroke-dasharray="5 5"/><polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg><p class="g">De {argent(min(v))} à {argent(max(v))}. Pointillés : le départ.</p>'


def page(titre, chiffres, corps, rafraichir=True):
    h = ''.join(f'<div><b class="{c}">{e(v)}</b>{e(n)}</div>' for n, v, c in chiffres)
    return f'''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{'<meta http-equiv="refresh" content="10">' if rafraichir else ''}<title>{e(titre)}</title><style>{STYLE}</style>
<header><h1>{e(titre)}</h1>{h}</header><main>{corps}</main><footer>Mis à jour le {time.strftime("%d/%m/%Y à %H:%M:%S")}. Vrais prix de Polymarket, argent FICTIF. Aucun pari réel n'est passé.</footer></html>'''
