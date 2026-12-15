# Centimes : trois stratégies de petits paris

**Trois stratégies de petits paris sur les marchés courts de Polymarket : acheter à 99 centimes ce qui est presque sûr, prendre à 15 centimes ce qui peut exploser, et chasser les écarts de prix.** Fait avec Claude Code. Vrais prix, argent fictif : tu vois laquelle des trois tient debout.
Outil gratuit de [@tradingtchaba](https://www.instagram.com/tradingtchaba/).

| Agent | Sa stratégie |
|---|---|
| Presque sûr | acheter à 98 centimes ou plus, juste avant la fin |
| Explosif | acheter à 15 centimes ou moins ce qui peut se retourner |
| Arbitrage | acheter les deux côtés quand leur total coûte moins de 1 dollar |
| Le comptable | compare la réussite à ce qu'il faut pour ne pas perdre |

## 1. Avant de commencer (une seule fois)

**Claude Code**, l'outil d'Anthropic qui fait tourner tout ça. Il demande un abonnement Claude payant (Pro ou plus).

- **Windows** : ouvre PowerShell (menu Démarrer, tape « PowerShell ») et colle cette ligne :
  ```
  irm https://claude.ai/install.ps1 | iex
  ```
- **Mac** : ouvre Terminal et colle cette ligne :
  ```
  curl -fsSL https://claude.ai/install.sh | bash
  ```

**Python 3** : installe-le depuis [python.org/downloads](https://www.python.org/downloads/). Sur Windows, coche **« Add python.exe to PATH »** au début de l'installation.

## 2. Démarrer

1. **Télécharge l'outil** : bouton vert **Code** en haut de cette page, puis **Download ZIP**. Dézippe le dossier où tu veux.
2. **Lance-le** :
   - **Windows** : double-clique sur **DEMARRER** (le fichier `DEMARRER.bat`), dans le dossier.
   - **Mac** : ouvre Terminal, tape `cd ` (avec l'espace), glisse le dossier dans la fenêtre, Entrée. Puis tape `claude "démarre"` et Entrée.
3. **La première fois**, Claude demande si tu fais confiance à ce dossier : réponds oui.

C'est tout. L'outil étudie des centaines de marchés déjà terminés, cherche les occasions du moment, et te dit laquelle des trois stratégies aurait gagné. Compte deux à trois minutes.

## 3. Ce que tu peux taper

| Tu tapes | Tu obtiens |
|---|---|
| `/centimes` | les trois stratégies, maintenant et dans le passé |
| `étudie 200 marchés` | une étude plus longue, donc plus sûre |
| `comment va l'arbitrage ?` | le bilan d'une stratégie |

**Jour et nuit** : double-clique sur `CENTIMES.bat` (sur Mac : `python3 outils/centimes.py veille 0`), puis ouvre `terminal.html`. Il se met à jour tout seul, sans utiliser ton forfait Claude. Le PC doit rester allumé.

## Ce que tu reçois

1. **L'étude du passé** : ce qu'auraient donné « presque sûr » et « explosif » sur les derniers marchés terminés, avec une conclusion calculée.
2. **Le terminal** (`terminal.html`) : les occasions du moment et un compte fictif de 200 $, par paris de 2 $ (un peu plus quand la plateforme impose un minimum de 5 parts).
3. **Le seuil à battre** : pour chaque pari, la part de réussite nécessaire pour seulement rentrer dans ses frais.

## Les trois stratégies, sans détour

- **Presque sûr.** À 99 centimes, tu gagnes 1 centime ou tu perds 99. Il faut gagner environ 99 fois sur 100 juste pour être à zéro. 100 % de réussite sur 200 paris ne prouve rien.
- **Explosif.** À 15 centimes, tu perds la plupart du temps, et c'est normal. La question est : est-ce que ça explose plus souvent que le prix ne le dit ?
- **Arbitrage.** Un des deux côtés paie toujours 1 dollar. Si les deux coûtent 98 centimes frais compris, il reste 2 centimes. C'est la seule stratégie sans pari sur la direction. Mais les écarts sont rares, petits, et d'autres programmes les prennent en une fraction de seconde.

## Un souci ?

- **« claude n'est pas reconnu »** : Claude Code n'est pas installé, ou la fenêtre était déjà ouverte pendant l'installation. Refais la partie 1, ferme tout, relance.
- **« Python est introuvable »** : installe Python (partie 1) en cochant « Add python.exe to PATH », puis relance.
- **Windows affiche un avertissement sur `DEMARRER.bat`** : c'est un simple fichier texte, tu peux l'ouvrir avec le Bloc-notes pour le lire. Tu peux aussi t'en passer : dans le dossier, clique dans la barre d'adresse, tape `cmd`, Entrée, puis tape `claude`.
- **Claude demande une autorisation** : il veut lancer `outils/centimes.py`, chercher en ligne ou enregistrer un fichier dans ce dossier. Réponds oui.
- **« La source ne répond pas »** : les sources gratuites limitent le nombre de demandes. Attends une minute et relance.
- **Autre chose** : écris ton problème à Claude, tel quel. Il connaît ce dossier.

## À savoir

- **Les chiffres de la vidéo viennent de son créateur.** Nous ne les avons pas vérifiés, et cet outil ne promet rien de pareil.
- Dans notre essai du 15/12/2026, sur près de 800 paris simulés par stratégie, « presque sûr » et « explosif » n'avaient **aucun avantage prouvé**. Relance l'étude pour voir aujourd'hui.
- L'étude utilise un prix par minute, plus 1 centime. C'est une estimation.
- En vrai, l'arbitrage est plus dur que dans l'outil : il faut acheter les deux côtés au même instant, et si un seul passe, tu as un pari.
- Les frais officiels sont comptés, lus en direct sur chaque marché.
- **Polymarket n'est pas ouvert partout.** D'après sa propre documentation (lue le 15/12/2026), on ne peut pas y ouvrir de pari depuis la France, la Belgique, l'Allemagne, l'Italie, le Royaume-Uni ou les États-Unis, entre autres. Lire les prix, ce que fait cet outil, ne demande aucun compte. Vérifie la règle de ton pays, et ne contourne pas un blocage.
- L'outil **ne passe aucun ordre** et ne se connecte à aucun portefeuille. Il analyse, tu décides.
- **Ce n'est pas un conseil en investissement, et aucun gain n'est promis.** Tu peux perdre tout l'argent engagé.

## Ce qu'il y a dedans

| Fichier ou dossier | À quoi il sert | Tu y touches ? |
|---|---|---|
| `DEMARRER.bat` | lance l'outil sur Windows, en double-cliquant | oui, pour démarrer |
| `README.md` | cette page | à lire |
| `CLAUDE.md` | les règles que Claude suit dans ce dossier | non |
| `.claude/` | les agents, la commande et les autorisations ([détail](.claude/README.md)) | non |
| `outils/` | lit les données publiques et fait les calculs ([détail](outils/README.md)) | non |
| `journal/` | ce que l'outil enregistre ([détail](journal/README.md)) | à lire |
| `config.exemple.json` | modèle de réglages. Claude crée ton `config.json` au premier démarrage | non |
| `CENTIMES.bat` | le terminal tourne jour et nuit, sans Claude | oui, si tu veux |
| `LICENSE` | licence MIT : tu peux modifier et partager | non |

Licence MIT.
