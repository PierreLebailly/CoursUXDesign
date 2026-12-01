---
title: "Contrôle et IA agentique"
weight: 8
description: "Human-in-the-loop, niveaux de contrôle, permissions"
type: slides
---

<!-- ==================== SLIDE 1 · Contrôle et IA agentique ==================== -->

<!-- : bg=bg-black bgimage=images/s01.jpeg .bandeau -->

# Contrôle et IA agentique

*L'UX-IA — partie 8*

<details class="teacher-notes">
<summary>Notes</summary>

**Prompt image**

Fichier : `images/s01.jpeg` · format 16:9

Image file name: s01.jpeg — save the generated image as s01.jpeg. An airplane cockpit at night: a human pilot and a humanoid robot copilot side by side, instruments glowing. Cover image: full-frame composition; the action may be centered, symmetrical or face-to-face. Dark moody background with teal and magenta neon rim lights. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 2 · Human-in-the-loop ==================== -->

<!-- : panneau-gauche=images/s02.jpeg -->

# ***Human-in-the-loop***<br><br>

## La supervision humaine doit être conçue

Un bouton « Valider » ne suffit pas.

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Si un humain valide des centaines de propositions qu'il ne peut pas vérifier, il devient probablement un tampon.

**Exemple**

Un opérateur doit pouvoir comprendre une recommandation et la refuser sans pénalité automatique. [En savoir plus](https://en.wikipedia.org/wiki/Death_of_Elaine_Herzberg)

- **Stanislav Petrov (1983)** : Le système soviétique annonce cinq missiles américains ; l'officier juge que c'est une fausse alerte et ne transmet pas. Il avait raison. [Source](https://fr.wikipedia.org/wiki/Stanislav_Petrov)
- **Uber, Tempe (2018)** : La conductrice de sécurité regardait son téléphone : une supervision humaine non conçue n'est pas une supervision. [Source](https://en.wikipedia.org/wiki/Death_of_Elaine_Herzberg)

**Question / relance**

> Qu'est-ce qui rend une validation humaine réellement efficace ?

**Point d'animation**

Identifier compétence, temps, information et autorité.

**Prompt image**

Fichier : `images/s02.jpeg` · format 16:9

Image file name: s02.jpeg — save the generated image as s02.jpeg. Close-up of a human hand firmly resting on a large lever of a control panel in the right half of the frame, a robotic hand right beside it: the human keeps the final control. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Dark moody background with teal and magenta neon rim lights. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 3 · Quatre niveaux de contrôle ==================== -->

<!-- : panneau-droite=images/s03.jpeg -->

# ***Quatre niveaux de contrôle***<br><br>

1. Informer.
2. Recommander.
3. Demander validation.
4. Agir avec possibilité d'arrêt.

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

C'est un continuum d'autonomie à adapter au risque.

**Exemple**

Un assistant peut rédiger un brouillon sans validation, mais demander confirmation avant d'envoyer un mail. [En savoir plus](https://fr.wikipedia.org/wiki/Véhicule_autonome)

- **Les niveaux de conduite autonome (SAE)** : De 0 (aucune aide) à 5 (aucun conducteur) : une échelle connue qui distingue informer, assister et agir. [Source](https://fr.wikipedia.org/wiki/Véhicule_autonome)

**Question / relance**

> Pour acheter un billet d'avion à 900 €, où placez-vous la validation ?

**Point d'animation**

Comparer plusieurs niveaux de risque.

**Prompt image**

Fichier : `images/s03.jpeg` · format 16:9

Image file name: s03.jpeg — save the generated image as s03.jpeg. A control panel with a large four-position rotary dial in the left half of the frame, each position lit in a different color; a human hand and a robotic hand, close together, both near the dial. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the left half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole right half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 4 · Le bouton « Valider » ==================== -->

<!-- : panneau-gauche=images/s04.jpeg -->

# ***Le bouton « Valider »***<br><br>

Un **bouton n'est pas du contrôle** si l'utilisateur **ne comprend pas ce qu'il valide**.

Afficher si nécessaire :

* *Action.*
* *Conséquence.*
* *Montant.*
* *Cible.*
* *Incertitude.*
* *Annulation.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Le contrôle doit être intelligible.

**Exemple**

Avant une réservation : hôtel, dates, prix et conditions d'annulation. [En savoir plus](https://en.wikipedia.org/wiki/2018_Hawaii_false_missile_alert)

- **Fausse alerte aux missiles à Hawaï (2018)** : Un employé choisit la mauvaise ligne dans un menu ; un million de personnes reçoivent « Ceci n'est pas un exercice ». [Source](https://en.wikipedia.org/wiki/2018_Hawaii_false_missile_alert)

**Question / relance**

> Valider quoi exactement ?

**Point d'animation**

Analyser un exemple de confirmation.

**Prompt image**

Fichier : `images/s04.jpeg` · format 16:9

Image file name: s04.jpeg — save the generated image as s04.jpeg. A person and a humanoid robot close together in the right half of the frame, the robot standing just behind the person's shoulder, waiting; the person hesitates, puzzled, in front of a single large glowing confirmation button on a screen near the center. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 5 · IA agentique · Une IA agentique peut ==================== -->

<!-- : panneau-droite=images/s05.jpeg -->

# ***IA agentique***<br><br>

Une **IA agentique peut** :

* *Observer.*
* *Raisonner.*
* *Utiliser des outils.*
* *Décider.*
* *Agir.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

On passe d'une IA qui produit une réponse à une IA qui produit des conséquences.

**Exemple**

Un agent recherche, compare, réserve et envoie une confirmation. [En savoir plus](https://openai.com/index/introducing-operator/)

- **Operator d'OpenAI (2025)** : Un agent qui navigue sur le web, remplit des formulaires et passe des commandes à la place de l'utilisateur. [Source](https://openai.com/index/introducing-operator/)
- **Computer Use d'Anthropic (2024)** : Claude prend le contrôle de la souris et du clavier d'un ordinateur pour réaliser une tâche. [Source](https://www.anthropic.com/news/3-5-models-and-computer-use)

**Question / relance**

> Que change l'UX quand l'IA peut agir sans attendre la fin de la conversation ?

**Point d'animation**

Distinguer réponse, recommandation et action.

**Prompt image**

Fichier : `images/s05.jpeg` · format 16:9

Image file name: s05.jpeg — save the generated image as s05.jpeg. A humanoid robot working autonomously in a modern office in the left half of the frame, operating several holographic tools and screens at once that float around it toward the center. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the left half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole right half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 6 · Exemple — Réserver un hôtel ==================== -->

<!-- : panneau-gauche=images/s06.jpeg -->

# ***Exemple — Réserver un hôtel***<br><br>

1. Recherche.
2. Filtres.
3. Disponibilité.
4. Sélection.
5. Réservation.
6. Confirmation.

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Chaque étape correspond à une permission et à une possibilité d'erreur.

**Exemple**

Clarifier la date exacte, le budget, le nombre de personnes et les conditions importantes avant d'agir. [En savoir plus](https://www.washingtonpost.com/technology/2025/02/07/openai-operator-ai-agent-chatgpt/)

- **Les œufs à 31 dollars (2025)** : Un journaliste du Washington Post demande à un agent de trouver des œufs pas chers ; l'agent les achète, livraison et pourboire compris. [Source](https://www.washingtonpost.com/technology/2025/02/07/openai-operator-ai-agent-chatgpt/)

**Question / relance**

> À quelle étape l'utilisateur doit-il reprendre la main ?

**Point d'animation**

Faire dessiner le parcours et les points de confirmation.

**Prompt image**

Fichier : `images/s06.jpeg` · format 16:9

Image file name: s06.jpeg — save the generated image as s06.jpeg. A sleek hotel reception desk in the right half of the frame: a humanoid robot concierge, standing beside the counter rather than across it, hands a key card to a traveler with a suitcase right next to it; both are in the right half, side by side, turned toward the viewer. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Warm natural light, soft golden tones. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 7 · Les permissions sont une question UX ==================== -->

<!-- : panneau-droite=images/s07.jpeg -->

# ***Les permissions sont une question UX***<br><br>

**Autoriser une IA à :**

* *Lire.*
* *Écrire.*
* *Acheter.*
* *Envoyer.*
* *Supprimer.*
* *Réserver.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Les permissions sont aussi des décisions d'expérience et de responsabilité.

**Exemple**

Lire un calendrier, envoyer un message et supprimer un fichier doivent correspondre à des niveaux de permission différents. [En savoir plus](https://developer.android.com/guide/topics/permissions/overview)

- **Cambridge Analytica (2018)** : Un quiz Facebook autorisé par 270 000 personnes donne accès aux données de 87 millions de profils. [Source](https://fr.wikipedia.org/wiki/Scandale_Facebook-Cambridge_Analytica)
- **L'injection de prompt** : Une page web cachant une consigne peut détourner un agent qui a le droit d'envoyer des mails ou de payer. [Source](https://en.wikipedia.org/wiki/Prompt_injection)

**Question / relance**

> Une permission « l'agent peut tout faire » est-elle une bonne UX ?

**Point d'animation**

Construire une matrice action / risque / permission / confirmation / annulation.

**Prompt image**

Fichier : `images/s07.jpeg` · format 16:9

Image file name: s07.jpeg — save the generated image as s07.jpeg. A humanoid robot and a person standing close together in the left half of the frame, facing a wall of glowing padlocks that extends toward the center and fades into darkness; the person hands the robot only one key. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the left half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole right half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Dark moody background with teal and magenta neon rim lights. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>
