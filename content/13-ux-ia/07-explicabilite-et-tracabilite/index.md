---
title: "Explicabilité et traçabilité"
weight: 7
description: "Expliquer à qui, journal d'un agent"
type: slides
---

<!-- ==================== SLIDE 1 · Explicabilité et traçabilité ==================== -->

<!-- : bg=bg-black bgimage=images/s01.jpeg .bandeau -->

# Explicabilité et traçabilité

<details class="teacher-notes">
<summary>Notes</summary>

**Prompt image**

Fichier : `images/s01.jpeg` · format 16:9

Image file name: s01.jpeg — save the generated image as s01.jpeg. A robotic hand holding a large magnifying glass that reveals the internal circuits and glowing neural network inside a humanoid robot's head. Cover image: full-frame composition; the action may be centered, symmetrical or face-to-face. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 2 · Explicabilité · Expliquer sert à ==================== -->

<!-- : panneau-gauche=images/s02.jpeg -->

# ***Explicabilité***<br><br>

**Expliquer sert à :**

* *Comprendre.*
* *Vérifier.*
* *Agir.*
* *Contester.*
* *Diagnostiquer.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Expliquer ne signifie pas forcément révéler tout le fonctionnement interne du modèle.

**Exemple**

L'utilisateur veut savoir pourquoi une transaction est bloquée ; le développeur veut connaître la version du modèle. [En savoir plus](https://www.cnil.fr/fr/reglement-europeen-protection-donnees/chapitre3)

- **Parcoursup** : Les candidats et les parents exigent de savoir comment les dossiers sont classés : l'explication devient un droit. [Source](https://fr.wikipedia.org/wiki/Parcoursup)

**Question / relance**

> Une explication de 300 pages est-elle une bonne explication UX ?

**Point d'animation**

Faire produire une explication courte et une explication experte.

**Prompt image**

Fichier : `images/s02.jpeg` · format 16:9

Image file name: s02.jpeg — save the generated image as s02.jpeg. A humanoid robot with a transparent glass chest showing its inner mechanisms and glowing data flows, standing in the right half of the frame; a person stands close beside it and looks inside with curiosity. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Light, airy background (soft grey, white or pale blue). Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 3 · Le faux sentiment d'explication ==================== -->

<!-- : panneau-droite=images/s03.jpeg -->

# ***Le faux sentiment d'explication***<br><br>

**Attention aux explications** :

* *Plausibles.*
* *Séduisantes.*
* *Rassurantes.*
* *Non vérifiables.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Une explication générée après coup peut donner une impression de causalité sans garantir qu'elle décrit réellement le processus interne.

**Exemple**

Une justification très convaincante mais impossible à relier à des traces réelles. [En savoir plus](https://www.anthropic.com/research/reasoning-models-dont-say-think)

- **Hans le Malin (1907)** : Un cheval semble compter ; il lit en fait les micro-réactions de son maître. Le résultat est juste, l'explication fausse. [Source](https://fr.wikipedia.org/wiki/Hans_le_Malin)
- **Le loup et la neige (2016)** : Un classifieur reconnaît les loups… parce qu'il y a de la neige sur la photo : l'outil d'explication LIME le révèle. [Source](https://arxiv.org/abs/1602.04938)

**Question / relance**

> Comment vérifier qu'une explication est réellement utile ?

**Point d'animation**

Demander un critère observable.

**Prompt image**

Fichier : `images/s03.jpeg` · format 16:9

Image file name: s03.jpeg — save the generated image as s03.jpeg. A humanoid robot performing a card magic trick in the left half of the frame for a small fascinated audience gathered right around it, all within the left half of the frame; the viewer can see a hidden card in its sleeve. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the left half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole right half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Dark moody background with teal and magenta neon rim lights. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 4 · Expliquer à qui ? ==================== -->

<!-- : panneau-gauche=images/s04.jpeg -->

# ***Expliquer à qui ?***<br><br>

| Destinataire | Besoin        |
| ------------ | ------------- |
| Utilisateur  | Comprendre    |
| Opérateur    | Contrôler     |
| Développeur  | Diagnostiquer |
| Auditeur     | Retracer      |
| Métier       | Contester     |

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

La même décision peut nécessiter plusieurs niveaux d'explication.

**Exemple**

Un recruteur reçoit une explication courte ; un auditeur dispose d'un historique détaillé. [En savoir plus](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32024R1689)

- **La notice de médicament** : Le patient lit la notice, le médecin le résumé des caractéristiques du produit : même médicament, deux explications. [Source](https://base-donnees-publique.medicaments.gouv.fr/)

**Question / relance**

> Que voudrait savoir un opérateur que l'utilisateur final n'a pas besoin de voir ?

**Point d'animation**

Faire produire quatre versions d'une même explication.

</details>

---

<!-- ==================== SLIDE 5 · Traçabilité · Un système peut conserver, selon le contexte ==================== -->

<!-- : panneau-droite=images/s05.jpeg -->

# ***Traçabilité***<br><br>

Un **système peut conserver**, selon le contexte :

* *Entrée.*
* *Contexte.*
* *Version du modèle.*
* *Outils utilisés.*
* *Actions.*
* *Décisions.*
* *Erreurs.*
* *Validation humaine.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Tracer ne signifie pas tout enregistrer sans limite. Il faut définir ce qui est nécessaire, proportionné, sécurisé et utile à l'audit.

**Exemple**

Pour une réservation automatique, conserver la demande, les critères, les résultats, la décision et la confirmation. [En savoir plus](https://fr.wikipedia.org/wiki/Enregistreur_de_vol)

- **Les boîtes noires des avions** : Enregistrer les paramètres et les voix permet de comprendre après coup : c'est la traçabilité qui a rendu l'aviation si sûre. [Source](https://fr.wikipedia.org/wiki/Enregistreur_de_vol)
- **Le scandale de la Poste britannique (Horizon)** : Des centaines de postiers condamnés à tort sur la foi d'un logiciel comptable défaillant, dont les journaux d'erreurs n'étaient pas montrés. [Source](https://en.wikipedia.org/wiki/British_Post_Office_scandal)

**Question / relance**

> Quelles traces sont indispensables si un agent réserve le mauvais billet ?

**Point d'animation**

Construire une liste minimale de logs.

**Prompt image**

Fichier : `images/s05.jpeg` · format 16:9

Image file name: s05.jpeg — save the generated image as s05.jpeg. Glowing footprints across a dark floor, each marked by a small holographic timestamp, starting near the center and leading to a humanoid robot standing in the distance in the left half of the frame. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the left half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole right half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Dark moody background with teal and magenta neon rim lights. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>

---

<!-- ==================== SLIDE 6 · Le journal d'un agent ==================== -->

<!-- : panneau-gauche=images/s06.jpeg -->

# ***Le journal d'un agent***<br><br>

1. *Demande utilisateur.*
2. *Recherche.*
3. *Appel API.*
4. *Résultat.*
5. *Choix.*
6. *Validation.*
7. *Action.*

<details class="teacher-notes">
<summary>Notes</summary>

**À dire**

Il faut pouvoir lire le journal comme un enquêteur.

**Exemple**

Identifier si l'erreur vient de la demande, de la recherche, du filtrage ou de la confirmation. [En savoir plus](https://fortune.com/2025/07/23/ai-coding-tool-replit-wiped-database-called-it-a-catastrophic-failure/)

- **Replit (2025)** : Un agent de programmation efface la base de données de production d'une entreprise, malgré la consigne de ne rien toucher. [Source](https://fortune.com/2025/07/23/ai-coding-tool-replit-wiped-database-called-it-a-catastrophic-failure/)
- **Knight Capital (2012)** : Un programme de trading mal déployé passe des millions d'ordres en 45 minutes : 440 millions de dollars de pertes. [Source](https://en.wikipedia.org/wiki/Knight_Capital_Group)

**Question / relance**

> Quelle étape voulez-vous pouvoir rejouer ?

**Point d'animation**

Faire repérer les événements manquants.

**Prompt image**

Fichier : `images/s06.jpeg` · format 16:9

Image file name: s06.jpeg — save the generated image as s06.jpeg. A humanoid robot writing in an old leather logbook at a desk in the right half of the frame, next to holographic screens showing a timeline of its actions that float toward the center. Composition: all the actors (people, humanoid robots, hands) are gathered close together within the right half of the frame, and the object of their action stays in that half too, reaching the center of the image at most; never place a person and a robot on opposite sides of the image, and never have figures facing or looking at each other across the frame; the whole left half, and especially its outer third, stays calm, uncluttered and softly out of focus, with a plain background, leaving free space for a text block. Warm natural light, soft golden tones. Photorealistic cinematic 3D render, 16:9 widescreen aspect ratio. Realistic humanoid robots: white ceramic and brushed-metal plating, visible mechanical joints and cables, thin glowing cyan light seams. Soft volumetric lighting, shallow depth of field, high detail. No text, no letters, no logos.
</details>
