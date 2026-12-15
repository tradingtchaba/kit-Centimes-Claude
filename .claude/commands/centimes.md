---
description: Étudie les marchés terminés, puis cherche les trois occasions du moment
argument-hint: "[nombre de marchés à étudier, par exemple 200]"
---

Nombre de marchés demandé : $ARGUMENTS (vide = 100).

1. **Le passé.** Lance `python outils/centimes.py etude 100` (ou le nombre demandé, 300 au maximum ; sur Mac : `python3`).
2. **Le présent.** Lance `python outils/centimes.py`. S'il y a une `erreur`, dis-la simplement et arrête-toi.
3. **Les quatre agents, en même temps.** Lance-les en parallèle (outil Task / Agent, quatre appels dans le même message) : `presque_sur`, `explosif`, `arbitrage`, `comptable`. Donne à chacun les deux JSON.
4. **Le rapport.** Écris `journal/AAAA-MM-JJ_HHMM.md` (heure locale) et affiche-le :

```
# Centimes · <date heure>
## <la conclusion du comptable, en une phrase>
| Stratégie | Étudiés | Réussite | Nécessaire | Pour 100 $ misés | Conclusion |
|---|---|---|---|---|---|
| Presque sûr | ... | ... % | ... % | ... $ | ... |
| Explosif | ... | ... % | ... % | ... $ | ... |
| Arbitrage | en direct seulement | | | | ... |
## En ce moment
- Presque sûr : <occasions, ou rien>
- Explosif : <occasions, ou rien>
- Arbitrage : <le meilleur écart en centimes, après frais>
## Le compte fictif
<capital> $ (départ <depart> $) · <paris_finis> paris réglés · frais payés <...> $
Analyse automatique, pas un conseil. C'est toi qui décides.
```

C'est le programme qui note les paris fictifs. N'en ajoute jamais toi-même.
