---
title: "Annexes"
weight: 99
description: "Toutes les mises en page et tous les styles, avec leur markdown à copier"
type: slides
---

<!-- ==================== SLIDE 1 · Titre en bandeau sur photo ==================== -->

<!-- : bg=bg-black bgimage=images/titre.jpeg .bandeau -->

# Annexes · Styles et mises en page

*Toutes les combinaisons, prêtes à copier : appuyez sur S*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : bg=bg-black bgimage=images/titre.jpeg .bandeau -->

# Annexes · Styles et mises en page

*Toutes les combinaisons, prêtes à copier : appuyez sur S*
```

<style>
.speaker-content pre { position: relative; font-size: 17px; line-height: 1.5; padding: 16px 18px; border-radius: 8px; overflow-x: auto; background: #15171c !important; border: 1px solid #3a3d46; white-space: pre-wrap; }
.speaker-content pre code { font-family: "SF Mono", Menlo, Consolas, monospace; }
.copier { position: absolute; top: 8px; right: 8px; font: 600 13px Roboto, sans-serif; color: #15171c; background: #5cc3b8; border: 0; border-radius: 6px; padding: 5px 10px; cursor: pointer; }
.copier.ok { background: #9ccf8a; }
#webslides .teacher-notes pre { display: none; }
</style>
<script>
document.addEventListener("DOMContentLoaded", function () {
  if (!document.body.classList.contains("speaker-view")) return;
  document.querySelectorAll(".speaker-content pre").forEach(function (pre) {
    var b = document.createElement("button"); b.className = "copier"; b.type = "button"; b.textContent = "Copier";
    b.addEventListener("click", function () {
      var txt = pre.querySelector("code") ? pre.querySelector("code").innerText : pre.innerText;
      function fait() { b.textContent = "Copié ✓"; b.classList.add("ok"); setTimeout(function () { b.textContent = "Copier"; b.classList.remove("ok"); }, 1500); }
      if (navigator.clipboard) navigator.clipboard.writeText(txt).then(fait); else { var t = document.createElement("textarea"); t.value = txt; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove(); fait(); }
    });
    pre.appendChild(b);
  });
});
</script>

</details>


---

<!-- ==================== SLIDE 2 · Mode d’emploi ==================== -->

# Mode d’emploi

Chaque slide de ce chapitre montre **une mise en page**.

* *Appuyez sur **S** : la vue speaker s’ouvre.*
* *Sous « Markdown », le code exact de la slide.*
* *Bouton **Copier**, puis collez dans votre `index.md`.*
* *Remplacez le texte et le nom des images.*

Une slide se termine par une ligne `---` seule.

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
# Mode d’emploi

Chaque slide de ce chapitre montre **une mise en page**.

* *Appuyez sur **S** : la vue speaker s’ouvre.*
* *Sous « Markdown », le code exact de la slide.*
* *Bouton **Copier**, puis collez dans votre `index.md`.*
* *Remplacez le texte et le nom des images.*

Une slide se termine par une ligne `---` seule.
```


</details>


---

<!-- ==================== SLIDE 3 · Slide de texte, fond crème ==================== -->

# Slide de texte (fond crème)

Sans ligne de mise en page ni image `sNN`, la slide est **crème**, texte noir.

* *Une puce en italique.*
* *Une puce avec un mot en **gras**.*
* Une puce normale, sans italique.

1. Une liste numérotée.
2. Deuxième point.

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
# Slide de texte (fond crème)

Sans ligne de mise en page ni image `sNN`, la slide est **crème**, texte noir.

* *Une puce en italique.*
* *Une puce avec un mot en **gras**.*
* Une puce normale, sans italique.

1. Une liste numérotée.
2. Deuxième point.
```

**Astuce**

Les mots en **gras** prennent la couleur d’accent (vert).


</details>


---

<!-- ==================== SLIDE 4 · Hiérarchie des titres ==================== -->

# Titre de niveau 1

## Titre de niveau 2

### Titre de niveau 3

Un paragraphe avec du **gras**, de l’*italique* et un [lien](https://www.nngroup.com).

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
# Titre de niveau 1

## Titre de niveau 2

### Titre de niveau 3

Un paragraphe avec du **gras**, de l’*italique* et un [lien](https://www.nngroup.com).
```


</details>


---

<!-- ==================== SLIDE 5 · Fond sombre ==================== -->

<!-- : sombre -->

# Fond sombre

Le mot `sombre` dans la ligne de mise en page met la slide en **noir**, texte blanc.

* *Idéal pour une slide de rupture.*
* *Ou pour une question à la salle.*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : sombre -->

# Fond sombre

Le mot `sombre` dans la ligne de mise en page met la slide en **noir**, texte blanc.

* *Idéal pour une slide de rupture.*
* *Ou pour une question à la salle.*
```


</details>


---

<!-- ==================== SLIDE 6 · Titre en bandeau, fond noir uni ==================== -->

<!-- : bg=bg-black .bandeau -->

# Un titre de section

*Sous-titre en italique*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : bg=bg-black .bandeau -->

# Un titre de section

*Sous-titre en italique*
```

**Astuce**

Même ligne que la slide de titre, sans `bgimage=` : bandeau sur fond noir uni.


</details>


---

<!-- ==================== SLIDE 7 · Photo plein écran, texte dessus ==================== -->

<!-- : sombre bgimage=images/photo-visages.jpeg .wrap -->

# Photo en fond

Texte posé directement sur la photo, sans panneau.

* *`.wrap` garde le texte au-dessus de la photo.*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : sombre bgimage=images/photo-visages.jpeg .wrap -->

# Photo en fond

Texte posé directement sur la photo, sans panneau.

* *`.wrap` garde le texte au-dessus de la photo.*
```

**Astuce**

À réserver aux photos sombres ou très calmes : sinon, préférez un panneau (slides suivantes).


</details>


---

<!-- ==================== SLIDE 8 · Panneau à gauche (pages paires) ==================== -->

<!-- : panneau-gauche=images/photo-rue.jpeg -->

# Panneau à gauche

Photo plein écran, texte dans un **panneau** à gauche.

* *Règle du cours : pages **paires**.*
* *La photo garde son sujet à droite.*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : panneau-gauche=images/photo-rue.jpeg -->

# Panneau à gauche

Photo plein écran, texte dans un **panneau** à gauche.

* *Règle du cours : pages **paires**.*
* *La photo garde son sujet à droite.*
```

**Astuce**

Dans `panneau-…`, le côté désigne le **texte**. La taille du texte s’ajuste seule pour remplir le panneau.


</details>


---

<!-- ==================== SLIDE 9 · Panneau à droite (pages impaires) ==================== -->

<!-- : panneau-droite=images/photo-atelier.jpeg -->

# Panneau à droite

Photo plein écran, texte dans un **panneau** à droite.

* *Règle du cours : pages **impaires**.*
* *La photo garde son sujet à gauche.*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : panneau-droite=images/photo-atelier.jpeg -->

# Panneau à droite

Photo plein écran, texte dans un **panneau** à droite.

* *Règle du cours : pages **impaires**.*
* *La photo garde son sujet à gauche.*
```


</details>


---

<!-- ==================== SLIDE 10 · Image à droite, côte à côte (fond sombre) ==================== -->

<!-- : image-droite=images/photo-piege.jpeg -->

# Image à droite

L’image occupe la moitié droite, le texte la moitié gauche, sur **fond sombre**.

* *Dans `image-…`, le côté désigne l’**image**.*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : image-droite=images/photo-piege.jpeg -->

# Image à droite

L’image occupe la moitié droite, le texte la moitié gauche, sur **fond sombre**.

* *Dans `image-…`, le côté désigne l’**image**.*
```


</details>


---

<!-- ==================== SLIDE 11 · Image à gauche, côte à côte (fond crème) ==================== -->

<!-- : clair image-gauche=images/photo-desert.jpeg -->

# Image à gauche, fond clair

Le mot `clair` passe la moitié texte en **crème**.

* *Même principe avec `image-droite`.*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : clair image-gauche=images/photo-desert.jpeg -->

# Image à gauche, fond clair

Le mot `clair` passe la moitié texte en **crème**.

* *Même principe avec `image-droite`.*
```


</details>


---

<!-- ==================== SLIDE 12 · Capture : slide entière en image ==================== -->

<!-- : capture=images/cubes.jpeg -->

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : capture=images/cubes.jpeg -->
```

**Astuce**

`capture=` affiche l’image en entier, sans la recadrer : schéma, copie d’écran, ancienne slide PowerPoint.


</details>


---

<!-- ==================== SLIDE 13 · Définition de dictionnaire ==================== -->

<!-- : .dico -->

# Ergonomie

*n. f.* — /ɛʁ.ɡɔ.nɔ.mi/

**Étym.** Du grec *ergon*, « travail », et *nomos*, « loi ».

1. Étude de l’**adaptation du travail et des outils** à l’être humain.
2. *Par ext.* Qualité d’un objet ou d’une interface **facile et agréable à utiliser**.

> « Ce site a une bonne ergonomie : on trouve tout du premier coup. »

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : .dico -->

# Ergonomie

*n. f.* — /ɛʁ.ɡɔ.nɔ.mi/

**Étym.** Du grec *ergon*, « travail », et *nomos*, « loi ».

1. Étude de l’**adaptation du travail et des outils** à l’être humain.
2. *Par ext.* Qualité d’un objet ou d’une interface **facile et agréable à utiliser**.

> « Ce site a une bonne ergonomie : on trouve tout du premier coup. »
```


</details>


---

<!-- ==================== SLIDE 14 · Définition sur photo ==================== -->

<!-- : panneau-gauche=images/photo-lapin.jpeg .dico -->

# Fable

*n. f.* — /fabl/

1. Petit récit où des **animaux parlent et agissent comme des humains**, souvent avec une morale.

<p class="dico__source">Illustration : le Lapin blanc de <b>John Tenniel</b> (1865), réinterprété par IA.</p>

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : panneau-gauche=images/photo-lapin.jpeg .dico -->

# Fable

*n. f.* — /fabl/

1. Petit récit où des **animaux parlent et agissent comme des humains**, souvent avec une morale.

<p class="dico__source">Illustration : le Lapin blanc de <b>John Tenniel</b> (1865), réinterprété par IA.</p>
```

**Astuce**

`.dico` se combine avec `panneau-gauche` ou `panneau-droite`.


</details>


---

<!-- ==================== SLIDE 15 · Deux colonnes ==================== -->

# Deux colonnes

|||

### Avant

* *L’utilisateur cherche.*
* *Il se trompe de menu.*

|||

### Après

* *Il trouve du premier coup.*
* *Il comprend pourquoi.*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
# Deux colonnes

|||

### Avant

* *L’utilisateur cherche.*
* *Il se trompe de menu.*

|||

### Après

* *Il trouve du premier coup.*
* *Il comprend pourquoi.*
```

**Astuce**

Chaque ligne `|||` seule ouvre une nouvelle colonne. Variante `|||v` sur la première : colonnes centrées verticalement.


</details>


---

<!-- ==================== SLIDE 16 · Trois colonnes ==================== -->

# Trois colonnes

|||

### Voir
L’interface **montre** l’état du système.

|||

### Comprendre
L’utilisateur **sait** ce qui se passe.

|||

### Agir
Il **peut** corriger ou annuler.

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
# Trois colonnes

|||

### Voir
L’interface **montre** l’état du système.

|||

### Comprendre
L’utilisateur **sait** ce qui se passe.

|||

### Agir
Il **peut** corriger ou annuler.
```


</details>


---

<!-- ==================== SLIDE 17 · Citation ==================== -->

<!-- : sombre -->

# Une citation

> « Le design n’est pas seulement ce à quoi ça ressemble. Le design, c’est comment ça marche. »
>
> — Steve Jobs

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : sombre -->

# Une citation

> « Le design n’est pas seulement ce à quoi ça ressemble. Le design, c’est comment ça marche. »
>
> — Steve Jobs
```


</details>


---

<!-- ==================== SLIDE 18 · Code avec coloration ==================== -->

# Exemple de code

```css
/* Bouton principal */
.bouton {
  background: #2a9d8f;
  color: white;
  border-radius: 8px;
}
```

```js
bouton.addEventListener("click", () => alert("Merci !"));
```

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

~~~~markdown
# Exemple de code

```css
/* Bouton principal */
.bouton {
  background: #2a9d8f;
  color: white;
  border-radius: 8px;
}
```

```js
bouton.addEventListener("click", () => alert("Merci !"));
```
~~~~

**Astuce**

Indiquez la langue après les trois accents graves : `css`, `js`, `html`, `python`, `json`… La coloration est automatique.


</details>


---

<!-- ==================== SLIDE 19 · Tableau et code dans le texte ==================== -->

# Tableau et `code` dans le texte

| Heuristique | Exemple |
|---|---|
| Visibilité de l’état | Barre de progression |
| Contrôle utilisateur | Bouton **Annuler** |
| Prévention des erreurs | Confirmation avant suppression |

Le raccourci `Cmd + Z` annule la dernière action.

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
# Tableau et `code` dans le texte

| Heuristique | Exemple |
|---|---|
| Visibilité de l’état | Barre de progression |
| Contrôle utilisateur | Bouton **Annuler** |
| Prévention des erreurs | Confirmation avant suppression |

Le raccourci `Cmd + Z` annule la dernière action.
```


</details>


---

<!-- ==================== SLIDE 20 · Images dans le texte, taille réglable ==================== -->

# Images dans le texte

![Les cubes](images/cubes.jpeg?h=260) ![Le désert](images/photo-desert.jpeg?h=260)

`?h=260` fixe la hauteur en pixels, `?w=40%` la largeur.

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
# Images dans le texte

![Les cubes](images/cubes.jpeg?h=260) ![Le désert](images/photo-desert.jpeg?h=260)

`?h=260` fixe la hauteur en pixels, `?w=40%` la largeur.
```


</details>


---

<!-- ==================== SLIDE 21 · Apparition progressive ==================== -->

# Apparition progressive

<!-- : .fadeInUp -->
- Chaque ligne précédée de la balise `.fadeInUp`…

<!-- : .fadeInUp -->
- …apparaît en glissant vers le haut…

<!-- : .fadeInUp -->
- …à l’arrivée sur la slide.

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
# Apparition progressive

<!-- : .fadeInUp -->
- Chaque ligne précédée de la balise `.fadeInUp`…

<!-- : .fadeInUp -->
- …apparaît en glissant vers le haut…

<!-- : .fadeInUp -->
- …à l’arrivée sur la slide.
```


</details>


---

<!-- ==================== SLIDE 22 · Animation au clic ==================== -->

<!-- : capture=images/cubes.jpeg -->

{{< anim src="images/cubes-calque-a.png" place="image" etape="1" debut="x=48%" fin="x=0" duree="4" alt="Rectangle droit" />}}
{{< anim src="images/cubes-calque-b.png" place="image" etape="1" debut="x=-48%" fin="x=0" duree="4" alt="Rectangle gauche" />}}

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : capture=images/cubes.jpeg -->

{{</* anim src="images/cubes-calque-a.png" place="image" etape="1" debut="x=48%" fin="x=0" duree="4" alt="Rectangle droit" /*/>}}
{{</* anim src="images/cubes-calque-b.png" place="image" etape="1" debut="x=-48%" fin="x=0" duree="4" alt="Rectangle gauche" /*/>}}
```

**Astuce**

→ lecture, → encore : fin, ← lecture inversée, ← encore : début, Espace : pause. Les calques sont des PNG transparents de la taille de l’image. Positions : `x=` `y=` (en % ou px), `o=` opacité, `s=` échelle, `r=` rotation.


</details>


---

<!-- ==================== SLIDE 23 · Vidéo au clic ==================== -->

<!-- : capture=images/phi-depart.jpeg -->

{{< anim video="images/phi-phenomen.mp4" place="image" zone="gauche=22% largeur=56% haut=0% hauteur=100%" debut="o=1" fin="o=1" duree="0.2" alt="vidéo" />}}

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : capture=images/phi-depart.jpeg -->

{{</* anim video="images/phi-phenomen.mp4" place="image" zone="gauche=22% largeur=56% haut=0% hauteur=100%" debut="o=1" fin="o=1" duree="0.2" alt="vidéo" /*/>}}
```

**Astuce**

→ lance la vidéo, Espace la met en pause. `zone=` place la vidéo dans l’image (en % de l’image).


</details>


---

<!-- ==================== SLIDE 24 · Notes du speaker : les rubriques ==================== -->

# Les rubriques des notes

Les notes s’écrivent dans un bloc `details` à la fin de la slide. Ouvrez le speaker (**S**) pour voir le rendu de chaque rubrique.

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Ce que je dis à l’oral.

**Exemple**

Une histoire ou un cas concret.

**Question / relance**

> Une question à poser à la salle ?

**Point d'animation**

Ce que je fais faire aux étudiants.

**Prompt image**

Fichier : `images/s24.jpeg` · format 16:9

Image file name: s24.jpeg — save the generated image as s24.jpeg. Description de l’image…

**Markdown**

```markdown
# Les rubriques des notes

Les notes s’écrivent dans un bloc `details` à la fin de la slide. Ouvrez le speaker (**S**) pour voir le rendu de chaque rubrique.

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Ce que je dis à l’oral.

**Exemple**

Une histoire ou un cas concret.

**Question / relance**

> Une question à poser à la salle ?

**Point d'animation**

Ce que je fais faire aux étudiants.

**Prompt image**

Fichier : `images/s24.jpeg` · format 16:9

Image file name: s24.jpeg — save the generated image as s24.jpeg. Description de l’image…

</details>
```


</details>


---

<!-- ==================== SLIDE 25 · Image automatique sNN ==================== -->

# Image automatique

Aucune ligne de mise en page ici : un fichier `images/s25.jpeg` suffit, il s’affiche **tout seul** sur la slide 25.

* *Pages paires : image à gauche ; impaires : à droite.*
* *`s25-gauche.jpeg` ou `s25-droite.jpeg` imposent le côté.*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
# Image automatique

Aucune ligne de mise en page ici : un fichier `images/s25.jpeg` suffit, il s’affiche **tout seul** sur la slide 25.

* *Pages paires : image à gauche ; impaires : à droite.*
* *`s25-gauche.jpeg` ou `s25-droite.jpeg` imposent le côté.*
```

**Astuce**

Une ligne de mise en page qui pointe vers une image `sNN` existante reste prioritaire.


</details>


---

<!-- ==================== SLIDE 26 · Animations · effets d’apparition ==================== -->

<!-- : scene=images/fond-animations.jpg -->

{{< objet place="gauche=3% haut=3% largeur=94% hauteur=9%" taille="30" couleur="#50C3B9" poids="bold" ancre="milieu" >}}Animations · effets d’apparition{{< /objet >}}
{{< objet place="gauche=3.0% haut=16.0% largeur=22% hauteur=16%" fond="#E4572E" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="1" effet="apparition" >}}clic 1 · apparition{{< /objet >}}
{{< objet place="gauche=27.0% haut=16.0% largeur=22% hauteur=16%" fond="#F3A712" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="2" >}}clic 2 · fondu{{< /objet >}}
{{< objet place="gauche=3.0% haut=36.0% largeur=22% hauteur=16%" fond="#29335C" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="3" effet="vol-bas" >}}clic 3 · vol-bas{{< /objet >}}
{{< objet place="gauche=27.0% haut=36.0% largeur=22% hauteur=16%" fond="#669BBC" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="4" effet="vol-haut" >}}clic 4 · vol-haut{{< /objet >}}
{{< objet place="gauche=3.0% haut=56.0% largeur=22% hauteur=16%" fond="#4CB944" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="5" effet="vol-gauche" >}}clic 5 · vol-gauche{{< /objet >}}
{{< objet place="gauche=27.0% haut=56.0% largeur=22% hauteur=16%" fond="#A23B72" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="6" effet="vol-droite" >}}clic 6 · vol-droite{{< /objet >}}
{{< objet place="gauche=3.0% haut=76.0% largeur=22% hauteur=16%" fond="#50C3B9" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="7" effet="zoom" >}}clic 7 · zoom{{< /objet >}}
{{< objet place="gauche=52% haut=14% largeur=46% hauteur=80%" fond="rgba(10,12,20,.88)" taille="11" couleur="#E6EDF3" marges="1.2% 1.4%" >}}<pre class="objet-code"><code>&lt;!-- : scene=images/fond-animations.jpg --&gt;

&#123;&#123;&lt; objet … apparait=&quot;1&quot; effet=&quot;apparition&quot; &gt;&#125;&#125;
&#123;&#123;&lt; objet … apparait=&quot;2&quot; &gt;&#125;&#125;
&#123;&#123;&lt; objet … apparait=&quot;3&quot; effet=&quot;vol-bas&quot; &gt;&#125;&#125;
&#123;&#123;&lt; objet … apparait=&quot;4&quot; effet=&quot;vol-haut&quot; &gt;&#125;&#125;
&#123;&#123;&lt; objet … apparait=&quot;5&quot; effet=&quot;vol-gauche&quot; &gt;&#125;&#125;
&#123;&#123;&lt; objet … apparait=&quot;6&quot; effet=&quot;vol-droite&quot; &gt;&#125;&#125;
&#123;&#123;&lt; objet … apparait=&quot;7&quot; effet=&quot;zoom&quot; &gt;&#125;&#125;

# fondu = effet par défaut (effet= facultatif)
# apparition = d’un coup, sans fondu
# ← revient en arrière, clic par clic</code></pre>{{< /objet >}}

<details class="teacher-notes">
<summary>Notes</summary>

Cliquez 7 fois : chaque boîte apparaît avec son effet. ← les fait disparaître une par une.

Toutes les options sont décrites en tête de `layouts/shortcodes/objet.html`.

</details>

---

<!-- ==================== SLIDE 27 · Animations · accent, disparition, simultané ==================== -->

<!-- : scene=images/fond-animations.jpg -->

{{< objet place="gauche=3% haut=3% largeur=94% hauteur=9%" taille="30" couleur="#50C3B9" poids="bold" ancre="milieu" >}}Animations · accent, disparition, simultané{{< /objet >}}
{{< objet place="gauche=3% haut=16% largeur=44% hauteur=13%" fond="#A23B72" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" accent="1 4" >}}accent aux clics 1 et 4{{< /objet >}}
{{< objet place="gauche=3% haut=33% largeur=21% hauteur=13%" fond="#4CB944" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="2" effet="zoom" >}}apparaît au clic 2{{< /objet >}}
{{< objet place="gauche=26% haut=33% largeur=21% hauteur=13%" fond="#4CB944" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="2" effet="zoom" >}}… en même temps{{< /objet >}}
{{< objet place="gauche=3% haut=50% largeur=44% hauteur=13%" fond="#E4572E" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" disparait="3" effet="vol-gauche" >}}disparaît au clic 3{{< /objet >}}
{{< objet place="gauche=3% haut=67% largeur=44% hauteur=13%" fond="#29335C" taille="16" couleur="#FFFFFF" poids="bold" align="center" ancre="milieu" apparait="3" disparait="5" effet="vol-bas" >}}apparaît au clic 3, disparaît au 5{{< /objet >}}
{{< objet place="gauche=3% haut=84% largeur=44% hauteur=10%" fond="#F3A712" taille="16" couleur="#141416" poids="bold" align="center" ancre="milieu" apparait="5" accent="6" >}}apparaît au clic 5 et pulse au 6{{< /objet >}}
{{< objet place="gauche=52% haut=14% largeur=46% hauteur=80%" fond="rgba(10,12,20,.88)" taille="11" couleur="#E6EDF3" marges="1.2% 1.4%" >}}<pre class="objet-code"><code>accent=&quot;1 4&quot;                 pulse aux clics 1 et 4
apparait=&quot;2&quot; effet=&quot;zoom&quot;     ← même numéro :
apparait=&quot;2&quot; effet=&quot;zoom&quot;     ← apparaissent ensemble
disparait=&quot;3&quot; effet=&quot;vol-gauche&quot;
apparait=&quot;3&quot; disparait=&quot;5&quot; effet=&quot;vol-bas&quot;
apparait=&quot;5&quot; accent=&quot;6&quot;

# exemple complet :
&#123;&#123;&lt; objet place=&quot;gauche=3% haut=16%
    largeur=44% hauteur=13%&quot;
    fond=&quot;#A23B72&quot; taille=&quot;16&quot;
    couleur=&quot;#FFFFFF&quot; align=&quot;center&quot;
    ancre=&quot;milieu&quot; accent=&quot;1 4&quot; &gt;&#125;&#125;
accent aux clics 1 et 4&#123;&#123;&lt; /objet &gt;&#125;&#125;</code></pre>{{< /objet >}}

<details class="teacher-notes">
<summary>Notes</summary>

6 clics. Clic 1 : pulsation. Clic 2 : deux boîtes ensemble. Clic 3 : une sort, une entre. Clic 4 : pulsation. Clic 5 : échange. Clic 6 : pulsation.

Toutes les options sont décrites en tête de `layouts/shortcodes/objet.html`.

</details>

---

<!-- ==================== SLIDE 28 · Animations · trajectoires (chemin) ==================== -->

<!-- : scene=images/fond-animations.jpg -->

{{< objet place="gauche=3% haut=3% largeur=94% hauteur=9%" taille="30" couleur="#50C3B9" poids="bold" ancre="milieu" >}}Animations · trajectoires (chemin){{< /objet >}}
{{< objet place="gauche=6% haut=22% largeur=38% hauteur=59.2%" fond="rgba(255,255,255,.08)" />}}
{{< objet place="gauche=6% haut=84% largeur=38% hauteur=8%" fond="rgba(0,0,0,.35)" taille="13" couleur="#DAE3F3" poids="bold" align="center" ancre="milieu" >}}départ → droite → bas → gauche → retour{{< /objet >}}
{{< objet place="gauche=6% haut=22% largeur=8% hauteur=14.2%" fond="#F3A712" chemin="1:0.3:0;2:0.3:0.45;3:0:0.45;4:0:0" />}}
{{< objet place="gauche=52% haut=14% largeur=46% hauteur=80%" fond="rgba(10,12,20,.88)" taille="11" couleur="#E6EDF3" marges="1.2% 1.4%" >}}<pre class="objet-code"><code>chemin=&quot;1:0.3:0;2:0.3:0.45;3:0:0.45;4:0:0&quot;

# clic:dx:dy en fraction de la slide
# 1:0.3:0     clic 1 → 30 % vers la droite
# 2:0.3:0.45  clic 2 → puis 45 % vers le bas
# 3:0:0.45    clic 3 → revient à gauche
# 4:0:0       clic 4 → position de départ

# le déplacement est mesuré depuis
# la position de départ (place=…)

&#123;&#123;&lt; objet place=&quot;gauche=6% haut=22%
    largeur=8% hauteur=14.2%&quot;
    fond=&quot;#F3A712&quot;
    chemin=&quot;1:0.3:0;2:0.3:0.45;3:0:0.45;4:0:0&quot; /&gt;&#125;&#125;</code></pre>{{< /objet >}}

<details class="teacher-notes">
<summary>Notes</summary>

4 clics : le carré fait le tour du cadre puis revient. Se combine avec apparait, disparait, accent.

Toutes les options sont décrites en tête de `layouts/shortcodes/objet.html`.

</details>

---

<!-- ==================== SLIDE 29 · Animations · texte au clic et touche M ==================== -->

<!-- : scene=images/photo-rue.jpeg texte-clic -->

{{< objet place="gauche=3% haut=8% largeur=42% hauteur=50%" fond="rgba(38,52,84,.84)" taille="28" couleur="#FFFFFF" marges="2% 2%" gras="34" couleur-gras="#50C3B9" >}}**Texte au clic**  \
On regarde d’abord la photo. \
Le texte arrive au **1er clic**, puis les animations éventuelles. \
Touche **M** : masquer / réafficher le texte.{{< /objet >}}
{{< objet place="gauche=58% haut=64% largeur=18% hauteur=26%" fond="#F3A712" apparait="1" effet="zoom" />}}
{{< objet place="gauche=52% haut=8% largeur=46% hauteur=50%" fond="rgba(10,12,20,.88)" taille="11" couleur="#E6EDF3" marges="1.2% 1.4%" >}}<pre class="objet-code"><code>&lt;!-- : scene=images/photo-rue.jpeg texte-clic --&gt;

# texte-clic : les zones de texte
# n’apparaissent qu’au 1er clic.
# les images restent visibles.

# les apparait= sont décalés d’un clic :
&#123;&#123;&lt; objet place=&quot;…&quot; fond=&quot;#F3A712&quot;
    apparait=&quot;1&quot; effet=&quot;zoom&quot; /&gt;&#125;&#125;
# → visible au 2e clic

# touche M : cache tout le texte
# de toutes les slides (aussi depuis
# la vue speaker).</code></pre>{{< /objet >}}

<details class="teacher-notes">
<summary>Notes</summary>

Arrivée : photo seule. Clic 1 : le texte. Clic 2 : l’image en zoom. Essayez M.

Toutes les options sont décrites en tête de `layouts/shortcodes/objet.html`.

</details>

---

<!-- ==================== SLIDE 30 · Fin ==================== -->

<!-- : bg=bg-black bgimage=images/titre.jpeg .bandeau -->

# Fin des annexes

*Copiez, collez, adaptez.*

<details class="teacher-notes">
<summary>Notes</summary>

**Markdown**

```markdown
<!-- : bg=bg-black bgimage=images/titre.jpeg .bandeau -->

# Fin des annexes

*Copiez, collez, adaptez.*
```


</details>
