---
name: export-md-docx
description: Convertit les cours Hugo/WebSlides Markdown en fichiers .docx avec mise en page 16:9 et repli JPG. Use when the user asks to exporter, enregistrer ou convertir un cours, un chapitre, index.md ou des slides en Word ou DOCX.
---

# Export Markdown vers DOCX

Utiliser le script Python fourni pour convertir un sujet de cours `content/**/index.md` en document Word.

## Procedure

1. Identifier précisément le fichier Markdown demandé. Ne jamais convertir `_index.md` comme un deck sans vérifier son contenu.
2. Vérifier les images référencées par le Markdown. Signaler les images absentes avant l'export.
3. Installer les dépendances uniquement si nécessaire :

   ```bash
   python3 -m pip install -r .opencode/skills/export-md-docx/requirements.txt
   ```

4. Lancer la conversion depuis la racine du projet :

   ```bash
   python3 .opencode/skills/export-md-docx/scripts/export_docx.py content/chemin/index.md --keep-jpg
   ```

5. Vérifier que le `.docx` existe, qu'il contient autant de pages que le deck contient de slides et que les JPG de repli sont lisibles.

## Regles de rendu

- Le document est au format paysage 16:9, une slide par page.
- Les slides simples et `image-gauche`/`image-droite` restent éditables dans Word.
- Les dispositions `capture`, `panneau-*`, `bgimage`, vidéo et shortcode sont rendues en JPG 1600 x 900 puis insérées pleine page. Ce repli privilégie la fidélité visuelle.
- `--keep-jpg` conserve les rendus dans `<nom>-jpg/`; l'utiliser par défaut pour permettre le contrôle.
- `--notes` inclut les notes enseignant uniquement dans les pages éditables. Ne pas l'activer sans demande explicite.
- `-o chemin/fichier.docx` permet de choisir la destination. Sans `-o`, la sortie va dans `content-offline/<dossier-du-deck>.docx`.

## Controle

Après conversion, inspecter le ZIP DOCX sans modifier le document :

```bash
unzip -t content-offline/nom.docx
```

Si une composition n'est pas correctement reproduite de manière éditable, la forcer vers le rendu JPG en ajoutant sa caractéristique à la condition `complexe` du script plutôt que de livrer une page dégradée.
