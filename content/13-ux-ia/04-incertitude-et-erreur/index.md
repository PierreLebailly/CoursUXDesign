---
title: "Incertitude et erreur"
weight: 4
description: "Concevoir l'incertitude, l'erreur comme interaction"
type: slides
---

<!-- ==================== SLIDE 1 · Incertitude et erreur ==================== -->

<!-- : bg=bg-black bgimage=images/s01.jpeg .bandeau -->

# Incertitude et erreur

<details class="teacher-notes">
<summary>Notes</summary>

**Prompt image**

Fichier : `images/s01.jpeg` · format 16:9

Image file name: s01.jpeg — save the generated image as s01.jpeg. Inside a grand natural-history museum hall, a humanoid robot curator proudly unveils, on a marble pedestal under a spotlight, a life-size chimera it has confidently reconstructed: the elegant body of a stag topped with the calm, realistic head of a middle-aged man, flawlessly rendered, perfectly lit and utterly convincing at first glance, yet plainly wrong. Subtle clues betray the error: one antler grows out of the man's ear, a front hoof ends in human fingers, faint glowing digital glitch fragments flicker along the seam of the neck. The robot pulls away a velvet drape with a satisfied, confident gesture, a small holographic seal of approval floating above the pedestal; around it, mounted skeletons and display cases fade into soft shadow. A plausible, fluent, convincing… and false creation. Cover image: full-frame composition; the action may be centered, symmetrical or face-to-face. Warm natural light, soft golden tones, deep museum shadows. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos, no labels on the display cases.
</details>

---

<!-- ==================== SLIDE 2 · L'IA peut se tromper ==================== -->

<!-- : panneau-gauche=images/s02.jpeg -->

# ***L'IA peut se tromper***<br><br>

Une **sortie peut être** :

* *Plausible.*
* *Fluide.*
* *Convaincante.*
* *Fausse.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Une erreur crédible est souvent plus dangereuse qu'une erreur absurde.

**Exemple**

Une référence bibliographique inexistante mais parfaitement présentée. [En savoir plus](https://en.wikipedia.org/wiki/Mata_v._Avianca,_Inc.)

- **Mata contre Avianca (2023)** : Un avocat new-yorkais cite six jurisprudences inventées par ChatGPT ; il est sanctionné par le juge. [Source](https://en.wikipedia.org/wiki/Mata_v._Avianca,_Inc.)
- **Les hallucinations** : Le terme désigne une réponse fausse mais formulée avec assurance : le phénomène est structurel, pas accidentel. [Source](https://fr.wikipedia.org/wiki/Hallucination_(intelligence_artificielle))

**Question / relance**

> Qu'est-ce qui vous fait douter d'une réponse de ChatGPT ?

**Point d'animation**

Lister les signaux de doute.

**Prompt image**

Fichier : `images/s02.jpeg` · format 16:9

Image file name: s02.jpeg — save the generated image as s02.jpeg. In a bright desert, a humanoid robot and a traveler stand close together in the right half of the frame; the robot confidently shows a holographic map, and the path it points to leads toward the center, to a mirage shimmering in the heat haze. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Warm natural light, soft golden tones. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 3 · Concevoir l'incertitude ==================== -->

<!-- : panneau-droite=images/s03.jpeg -->

# ***Concevoir l'incertitude***<br><br>

* *Limites explicites.*
* *Alternatives.*
* *Sources.*
* *Clarification.*
* *Vérification.*
* *Niveau de confiance adapté.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

L'incertitude doit aider à décider. Un score numérique peut donner une fausse précision.

**Exemple**

Proposer deux interprétations et demander à l'utilisateur de préciser son intention. [En savoir plus](https://pair.withgoogle.com/guidebook-v2/chapter/explainability-trust/)

- **La météo et la « probabilité de pluie »** : Tout le monde comprend « 70 % de risque de pluie » : l'incertitude affichée aide à décider, sans prétendre savoir. [Source](https://en.wikipedia.org/wiki/Probability_of_precipitation)
- **Le cercle bleu de Google Maps** : Plus le cercle autour de votre position est grand, moins le GPS est sûr de lui : une incertitude rendue visible. [Source](https://support.google.com/maps/answer/2839911)

**Question / relance**

> « 82 % de confiance » : utile dans quel contexte ?

**Point d'animation**

Comparer santé, création, administration et divertissement.

**Prompt image**

Fichier : `images/s03.jpeg` · format 16:9

Image file name: s03.jpeg — save the generated image as s03.jpeg. A humanoid robot and a person standing close together in the left half of the frame; the robot holds a holographic compass whose needle wavers, translucent probability clouds and alternative routes float toward the center, and the person compares the options. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the left half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole right half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Dark moody background with teal and magenta neon rim lights. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 4 · L'erreur devient une interaction ==================== -->
<!-- : panneau-gauche=images/s04.jpeg -->
# ***L'erreur devient une interaction***<br><br>

## → Détecter 
## → Comprendre 
## → Corriger 
## → Récupérer 
## → Apprendre

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Une erreur IA doit devenir un parcours de récupération.

**Exemple**

Une IA classe un document dans la mauvaise catégorie et permet de corriger cette catégorie. [En savoir plus](https://support.google.com/mail/answer/1366858)

- **« Annuler l'envoi » de Gmail** : Quelques secondes pour rattraper une erreur : la récupération est prévue dans l'interface. [Source](https://support.google.com/mail/answer/2819488)

**Question / relance**

> Quel contrôle donneriez-vous à l'utilisateur ?

**Point d'animation**

Faire dessiner un parcours d'erreur.

**Prompt image**

Fichier : `images/s04.jpeg` · format 16:9

Image file name: s04.jpeg — save the generated image as s04.jpeg. A humanoid robot and a person standing close together in the right half of the frame, correcting a mistake together on a large glass board that extends toward the center: the robot erases a glowing wrong line while the person draws the right one. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 5 · Exemple — Transaction suspecte ==================== -->

<!-- : panneau-droite=images/s05.jpeg -->


# ***Exemple — Transaction suspecte***<br><br>

**Au lieu de :**

> Transaction refusée.

Préférer :

* *Raison compréhensible.*
* *Incertitude.*
* *Action alternative.*
* *Possibilité de contestation.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Il faut fournir suffisamment d'informations pour agir sans révéler inutilement des détails sensibles.

**Exemple**

« Cette transaction est inhabituelle pour votre compte. Vérifiez le montant et le commerçant. » [En savoir plus](https://en.wikipedia.org/wiki/3-D_Secure)

- **3-D Secure** : Le code reçu par SMS ou la validation dans l'appli bancaire : une transaction douteuse devient une question posée à l'utilisateur, pas un refus sec. [Source](https://en.wikipedia.org/wiki/3-D_Secure)

**Question / relance**

> Que faut-il expliquer, et que vaut-il mieux ne pas afficher ?

**Point d'animation**

Distinguer transparence, sécurité et confidentialité.

**Prompt image**

Fichier : `images/s05.jpeg` · format 16:9

Image file name: s05.jpeg — save the generated image as s05.jpeg. A café counter: in the left half of the frame, a payment terminal shows a gentle orange alert icon, a customer's hand holds a bank card, and a small robotic assistant arm right next to it offers an alternative option on a second screen toward the center. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the left half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole right half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Warm natural light, soft golden tones. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>
