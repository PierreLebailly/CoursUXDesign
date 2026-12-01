---
title: "Données et biais"
weight: 3
description: "Données non neutres, biais, cas COMPAS"
type: slides
---

<!-- ==================== SLIDE 1 · Données et biais ==================== -->

<!-- : bg=bg-black bgimage=images/s01.jpeg .bandeau -->

# Données et biais

<details class="teacher-notes">
<summary>Notes</summary>

**Prompt image**

Fichier : `images/s01.jpeg` · format 16:9

Image file name: s01.jpeg — save the generated image as s01.jpeg. A vast server room with endless rows of racks and blinking lights, a lone humanoid robot walking down the central aisle, symmetrical composition. Cover image: full-frame composition; the action may be centered, symmetrical or face-to-face. Dark moody background with teal and magenta neon rim lights. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 2 · Les données ne sont pas neutres ==================== -->

<!-- : panneau-gauche=images/s02.jpeg -->

# ***Les données ne sont pas neutres***<br><br>

Un **dataset reflète des choix** :

* *Qui est **observé** ?*
* *Qui est **absent** ?*
* *Comment les **catégories** sont-elles définies ?*
* *Quelles **erreurs** sont tolérées ?*
* *Qui produit les **annotations** ?*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Les données ne sont pas la réalité. Ce sont des traces de la réalité produites par un dispositif de mesure.

**Exemple**

Une base de reconnaissance faciale sous-représentant certains groupes peut être moins performante pour ces groupes. [En savoir plus](https://www.media.mit.edu/projects/gender-shades/overview/)

- **Gender Shades (2018)** : Joy Buolamwini montre que la reconnaissance faciale d'IBM, Microsoft et Face++ se trompe bien plus sur les femmes à la peau foncée. [Source](https://www.media.mit.edu/projects/gender-shades/overview/)
- **Les mannequins de crash-test** : Longtemps modelés sur un corps d'homme moyen : les femmes sont plus gravement blessées à accident égal. [Source](https://en.wikipedia.org/wiki/Crash_test_dummy)

**Question / relance**

> Qui n'apparaît pas dans ce dataset ?

**Point d'animation**

Faire réfléchir aux absences du dataset.

**Prompt image**

Fichier : `images/s02.jpeg` · format 16:9

Image file name: s02.jpeg — save the generated image as s02.jpeg. Top-down view of a crowded city square: on the right side of the frame, some people are highlighted by holographic scanning frames while others stay in shadow, unseen; a humanoid robot observes them from a balcony at the right edge; the left side of the square is an empty, softly lit pavement. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 3 · Dataset déséquilibré ==================== -->

<!-- : panneau-droite=images/s03.jpeg -->

# ***Dataset déséquilibré***<br><br>

## Exemple d'apprentissage

* *95 % de cas A.*
* *5 % de cas B.*

<br>

<br>

Un modèle qui prédit toujours A obtient déjà 95 % de bonnes réponses

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Une bonne performance globale peut masquer une mauvaise performance sur une population minoritaire.

**Exemple**

Un système médical performant globalement peut détecter mal une pathologie rare. [En savoir plus](https://en.wikipedia.org/wiki/Accuracy_paradox)

- **Le paradoxe de Simpson** : Une tendance visible dans chaque groupe peut s'inverser quand on mélange les groupes : la moyenne globale ment. [Source](https://fr.wikipedia.org/wiki/Paradoxe_de_Simpson)
- **Les oxymètres de pouls (2020)** : Pendant le Covid, on découvre qu'ils surestiment l'oxygène chez les patients noirs : appareils calibrés surtout sur des peaux claires. [Source](https://www.nejm.org/doi/full/10.1056/NEJMc2029240)

**Question / relance**

> Quel indicateur regarderiez-vous à la place de l'accuracy seule ?

**Point d'animation**

Introduire précision, rappel, faux positifs et faux négatifs.

**Prompt image**

Fichier : `images/s03.jpeg` · format 16:9

Image file name: s03.jpeg — save the generated image as s03.jpeg. A large antique balance scale in a minimal white room, standing in the left half of the frame: one pan overflowing with hundreds of glowing cyan data cubes and sinking low, the other pan, toward the center, holding a single magenta cube, raised high; a humanoid robot right beside the scale looks at it, puzzled. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the left half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole right half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 4 · Où apparaissent les biais ? ==================== -->

<!-- : panneau-gauche=images/s04.jpeg -->


# ***Où apparaissent les biais ?***<br><br>

Les **biais apparaîssent dans** :

1. Les données historiques.
2. L'échantillonnage.
3. L'étiquetage.
4. Les variables choisies.
5. La métrique.
6. Le seuil de décision.
7. L'interface.
8. L'usage humain.

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Le biais n'est pas forcément une ligne de code. Il peut être produit avant, pendant ou après l'entraînement.

**Exemple**

Une variable apparemment neutre peut être fortement corrélée à une caractéristique sociale. [En savoir plus](https://www.science.org/doi/10.1126/science.aax2342)

- **Apple Card (2019)** : Des couples aux revenus partagés obtiennent des plafonds de crédit jusqu'à vingt fois plus bas pour la femme ; enquête du régulateur new-yorkais. [Source](https://en.wikipedia.org/wiki/Apple_Card)
- **Les allocations familiales aux Pays-Bas (2021)** : Un algorithme de détection de fraude cible les familles à double nationalité ; le scandale fait tomber le gouvernement. [Source](https://en.wikipedia.org/wiki/Dutch_childcare_benefits_scandal)

**Question / relance**

> Le biais peut-il être créé après l'entraînement ?

**Point d'animation**

Construire une chaîne de risques.

**Prompt image**

Fichier : `images/s04.jpeg` · format 16:9

Image file name: s04.jpeg — save the generated image as s04.jpeg. A humanoid robot standing in the right half of the frame, pouring a stream of glowing data particles through a cascade of sieves and funnels that descends toward the center; at each stage some particles get stuck or change color. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 5 · Le biais peut venir de l'UX ==================== -->


<!-- : panneau-droite=images/s05.jpeg -->

# ***Le biais peut venir de l'UX***<br><br>

Une **interface peut** :

* *Rendre certaines erreurs invisibles.*
* *Imposer une catégorie.*
* *Orienter le choix.*
* *Empêcher la contestation.*
* *Encourager une confiance excessive.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Même un modèle correctement évalué peut être mal intégré dans une expérience.

**Exemple**

Une recommandation affichée comme une vérité certaine, sans possibilité de correction. [En savoir plus](https://fr.wikipedia.org/wiki/Biais_d'automatisation)

- **Le don d'organes et l'option par défaut** : Les pays où le don est coché par défaut ont des taux de donneurs bien plus élevés : la présentation oriente le choix. [Source](https://en.wikipedia.org/wiki/Default_effect)
- **Les dark patterns** : Des interfaces conçues pour orienter : case précochée, bouton « Refuser » caché, désabonnement introuvable. [Source](https://en.wikipedia.org/wiki/Dark_pattern)

**Question / relance**

> Comment une interface peut-elle amplifier un biais statistique ?

**Point d'animation**

Demander des exemples dans les recommandations ou la modération.

**Prompt image**

Fichier : `images/s05.jpeg` · format 16:9

Image file name: s05.jpeg — save the generated image as s05.jpeg. Close-up of a touch-screen form held in a robotic hand in the left half of the frame, showing only two oversized checkboxes, forcing a choice; a person's finger, right next to the robotic hand, hesitates above the screen. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the left half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole right half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 6 · Étude de cas — COMPAS ==================== -->

<!-- : panneau-gauche=images/s06.jpeg -->

# ***Étude de cas — COMPAS***<br><br>

## Questions centrales

* *Faux positifs.*
* *Faux négatifs.*
* *Définitions de l'équité.*
* *Coût des erreurs.*
* *Responsabilité.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Présenter COMPAS comme un cas d'école sur les erreurs et les définitions de l'équité, pas comme une preuve simpliste qu'un algorithme est raciste.

**Exemple**

Un faux positif peut conduire à surestimer le risque d'une personne ; un faux négatif peut conduire à le sous-estimer. [En savoir plus](https://www.propublica.org/article/machine-bias-risk-assessments-in-criminal-sentencing)

- **ProPublica, « Machine Bias » (2016)** : L'enquête qui a révélé l'écart de faux positifs entre accusés noirs et blancs dans les scores COMPAS. [Source](https://www.propublica.org/article/machine-bias-risk-assessments-in-criminal-sentencing)
- **Loomis contre Wisconsin (2016)** : Un condamné conteste une peine fondée en partie sur un score COMPAS dont il ne peut pas connaître le fonctionnement. [Source](https://en.wikipedia.org/wiki/Loomis_v._Wisconsin)

**Question / relance**

> Qui paie le coût d'un faux positif ? Et celui d'un faux négatif ?

**Point d'animation**

Faire expliciter les parties prenantes.

**Prompt image**

Fichier : `images/s06.jpeg` · format 16:9

Image file name: s06.jpeg — save the generated image as s06.jpeg. A solemn courtroom: a defendant seen from behind and a humanoid robot clerk standing close beside them in the right half of the frame, in front of the judge's bench, which is also in the right half and holds a large screen displaying an abstract risk gauge. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Warm natural light, soft golden tones. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>
