---
title: "Tableau de bord"
type: tableau
build:
  list: never   # n'apparaît pas dans la grille d'accueil ni dans l'ordre des chapitres

titre_cours: "UX Design · cours 01 à 13"

# Le cours est découpé en parties qui s'enchaînent sur une seule barre d'avancement.
# Chaque partie a son budget, réparti entre ses sujets au prorata du nombre de slides.
#   cle = "racine"    → les sujets placés directement à la racine (cours 01 à 12)
#   cle = "<dossier>" → les sujets d'un chapitre (ex. 13-ux-ia)
# Pour imposer la durée d'un sujet : bouton « Modifier le temps prévu » du tableau de bord,
# ou « duree: 30 » (minutes) dans le front matter du sujet.
blocs:
  - cle: "racine"
    titre: "Cours 01 à 12"
    heures: 17.5
  - cle: "13-ux-ia"
    titre: "13 · UX & IA"
    heures: 5

# Dossiers ignorés par le suivi
exclure: ["99-annexes"]
---
