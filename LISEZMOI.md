# Cours UX — structure Hugo

Lancer : `python3 serveur.py` puis ouvrir http://localhost:1313/

## Reprise après un arrêt
- `etat-session.json` mémorise la dernière page de cours et sa slide.
- Au premier passage sur l'accueil après un redémarrage du serveur, cette page est restaurée automatiquement.
- Dans la vue speaker, la position de défilement est mémorisée séparément pour chaque slide.
- Le fichier est relu à chaque lancement de `serveur.py`. Un lancement direct avec `hugo server` ne permet pas de l'écrire.

## Arborescence
- `content/_index.md` : page d'accueil (texte d'intro + vignettes)
- dossier avec `_index.md` = **chapitre** (intro + vignettes de ses sous-dossiers) — ex. `13-ux-ia/`
- dossier avec `index.md` = **sujet** (présentation WebSlides) + son dossier `images/`
- l'ordre des vignettes suit `weight:` dans l'en-tête de chaque fichier
- la vignette reprend la 1re image du deck (ou `vignette: images/x.jpg` dans l'en-tête)

## Mises en page (1re ligne d'une slide)
- `<!-- : image-gauche=images/x.jpg -->` / `image-droite=` : photo sur une moitié, texte sur l'autre
- `<!-- : panneau-gauche=images/x.jpg -->` / `panneau-droite=` : photo plein écran + panneau de texte translucide
- `<!-- : capture=images/x.jpg -->` : slide affichée en image (compositions reprises telles quelles du PowerPoint)
- `<!-- : clair image-droite=... -->` : variante fond clair
- `<!-- : bg=bg-black bgimage=images/x.jpg .bandeau -->` : slide titre (photo + bandeau)
- `**gras**` = mot-clé en turquoise
- taille d'une image, une par une : `![UI](images/x.png?h=300)` (hauteur en px) ou `?w=40%` (largeur) ; un nombre seul = px, sinon l'unité indiquée (rem, vh, %…)

## Présentation
Flèches pour naviguer, **S** pour ouvrir la vue speaker de CE deck (synchronisée, notes = `<details class="teacher-notes">`).

## Taille du texte
Survolez le coin haut-droit : **A−** / **A+** (pas de 2 px), **↺** pour revenir à l'origine.
Trois réglages indépendants, mémorisés dans le navigateur (cookie : conservés même si `hugo server` change de port) : **Slides** (toutes les présentations), **Speaker**, **Vignettes** (accueil et chapitres). La barre affiche lequel vous réglez.

## Repères de slides (pour l'édition)
Chaque slide commence par un commentaire invisible à l'écran :
`<!-- ==================== SLIDE 9 · UI is not UX ==================== -->`
Le titre est libre : modifiez-le à votre guise, il sert aussi de titre dans le speaker quand la slide n'a pas de titre.
Après ajout ou suppression de slides, les numéros ne se mettent pas à jour tout seuls : renumérotez à la main.

## Images automatiques (sans toucher au markdown)
Déposez dans le dossier `images/` d'un sujet un fichier nommé d'après le numéro de slide :
- `s01.jpg` : fond de la slide de titre, et vignette du sujet sur la page du chapitre
- `s04.jpg` : grande image à côté du texte de la slide 4 (côté alterné automatiquement)
- `s04-gauche.jpg` / `s04-droite.jpg` : pour forcer le côté
Formats : jpg, png, webp. Une slide qui a déjà sa propre mise en page (`<!-- : … -->`) n'est pas modifiée.

## Navigation entre chapitres
- En haut à gauche, un fil d'Ariane cliquable : `UX Design / 13 · L'UX-IA / 01 · Introduction` (aussi dans le speaker).
- Dernière slide d'un sujet : bouton « Chapitre suivant → » en bas à droite (sauf tout dernier sujet).
- Première slide : bouton « ← Chapitre précédent » en bas à gauche (sauf tout premier sujet) ; il ouvre la dernière slide du sujet précédent.
- L'ordre suit `weight:` des chapitres puis des sous-chapitres. Le numéro affiché vient du nom de dossier (`13-ux-ia` → 13).

## Notes en présentation
« Notes » est en bas à gauche de chaque slide, invisible tant que la souris n'y passe pas. La vue speaker (touche S) les affiche en entier.

## Prompts d'images (chapitre 13)
Chaque slide illustrable du chapitre UX-IA a, tout en bas de ses notes, un bloc **Prompt image** (format 16:9) avec le nom de fichier à utiliser (`images/sNN.jpg`). Générez l'image dans l'outil de votre choix, enregistrez-la sous ce nom : elle s'affiche automatiquement.
