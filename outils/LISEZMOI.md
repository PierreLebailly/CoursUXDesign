# Outils de conversion PowerPoint → scènes Hugo

Pour reconstruire une slide PowerPoint en « scène » (fond d'origine + objets indépendants) :

```bash
# 1) convertir les slides 3, 6 et 9 (numéros des slides visibles du PowerPoint)
python3 outils/ppt2scene.py "04 - Définitions.pptx" /tmp/conv04 3 6 9
# 2) remplacer, dans index.md, les slides « capture=… » correspondantes
python3 outils/inserer.py content/04-definitions/index.md /tmp/conv04/scenes.json
cp /tmp/conv04/images/* content/04-definitions/images/
```

Nécessite LibreOffice (`soffice`), poppler (`pdftocairo`), Python 3 avec `python-pptx`, `Pillow`, `numpy`.
Pour une slide qui a déjà des calques {{< anim >}}, lancer avec `SANS_ANIM=26,27` : les objets animés du PowerPoint ne sont pas recopiés.

## Syntaxe dans index.md
- `<!-- : scene=images/06-fond.jpg -->` : slide PowerPoint reconstruite (16:9)
- `<!-- : scene=images/06-fond.jpg texte-clic -->` : le texte n'apparaît qu'au clic suivant (marche aussi avec panneau-…, image-…)
- `{{< objet src="images/06-objet-1.png" place="gauche=52% haut=17% largeur=50% hauteur=56%" />}}` : image ou dessin
- `{{< objet place="…" taille="36" couleur="#4472C4" align="center" >}}Texte **gras**{{< /objet >}}` : zone de texte (voir l'en-tête de layouts/shortcodes/objet.html)
- Touche **M** : masque / réaffiche le texte (aussi depuis la vue speaker)
