# Cours UX Design — historique des versions

La version courante est dans `hugo.toml` (`[params] version`) et s'affiche dans le pied de chaque slide.

## 1.2 — 13/11/2026
- Chapitre 99 : 4 slides d'exemple d'animations (26 à 29), chacune avec un bloc de code montrant les options :
  effets d'apparition (apparition, fondu, vol-bas/haut/gauche/droite, zoom), accent, disparition,
  apparitions simultanées, trajectoires (chemin), texte au clic et touche M.
- Style des blocs de code dans un {{< objet >}} (`pre.objet-code`).

## 1.1 — 13/11/2026
- Chapitres 01 à 12 : toutes les slides (sauf les couvertures) refaites à partir des PowerPoint.
  Chaque slide garde le fond d'origine, et chaque texte, image ou dessin posé dessus est un objet séparé (`{{< objet >}}`).
  La mise en forme du texte suit le PowerPoint : couleurs, tailles, gras, interlignes, lignes vides.
- Animations d'apparition, de disparition, d'accent et de trajectoire reprises du PowerPoint (ch.03 et ch.11).
  → / Entrée / Espace / clic souris / flèche → à l'écran : étape suivante. ← (clavier ou écran) : étape précédente.
  En revenant d'une slide suivante, la slide s'affiche dans son état final.
- Chapitre 10 : les calques animés et les vidéos existants sont conservés (slides 18, 23, 26 à 32, 35).
- Les notes et les `texte-clic` sont conservés ; la partie « Texte de la slide » des notes est retirée.
- Texte des slides sélectionnable ; la touche M le masque toujours.
- Pied de slide « UX Design v1.1 - © 2026 Pierre Lebailly ».
- Outils : `outils/ppt2scene.py` lit maintenant les animations ; `outils/inserer2.py` remplace n'importe quelle slide.

## 1.0
- Version de référence envoyée par Pierre (slides `capture=` remplacées par des scènes, texte au clic, touche M,
  boutons chapitre précédent / suivant, numéros de chapitre, tableau de bord).
