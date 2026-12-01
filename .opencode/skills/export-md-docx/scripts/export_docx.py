#!/usr/bin/env python3
"""Convertit un deck Hugo/WebSlides Markdown en document Word 16:9."""

from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path


DIRECTIVE_RE = re.compile(r"<!--\s*:\s*(.*?)\s*-->")
IMAGE_RE = re.compile(r"!\[[^]]*]\(([^) ?]+)(?:\?[^)]*)?\)")
HTML_IMAGE_RE = re.compile(r'<img\s+[^>]*src=["\']([^"\']+)["\'][^>]*>', re.I)
NOTES_RE = re.compile(r'<details\s+class=["\']teacher-notes["\'][^>]*>.*?</details>', re.I | re.S)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
MARKUP_RE = re.compile(r"[*_`>#]|\\(?=\s|$)")


def dependances():
    try:
        from docx import Document
        from docx.enum.section import WD_ORIENT
        from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.shared import Inches, Pt, RGBColor
        from PIL import Image, ImageDraw, ImageFont, ImageOps
    except ImportError as exc:
        raise SystemExit(
            "Dependances manquantes. Installez-les avec :\n"
            "  python3 -m pip install -r .opencode/skills/export-md-docx/requirements.txt"
        ) from exc
    return {
        "Document": Document,
        "WD_ORIENT": WD_ORIENT,
        "WD_CELL_VERTICAL_ALIGNMENT": WD_CELL_VERTICAL_ALIGNMENT,
        "WD_ALIGN_PARAGRAPH": WD_ALIGN_PARAGRAPH,
        "OxmlElement": OxmlElement,
        "qn": qn,
        "Inches": Inches,
        "Pt": Pt,
        "RGBColor": RGBColor,
        "Image": Image,
        "ImageDraw": ImageDraw,
        "ImageFont": ImageFont,
        "ImageOps": ImageOps,
    }


def lire_deck(chemin: Path) -> tuple[dict[str, str], list[str]]:
    texte = chemin.read_text(encoding="utf-8")
    meta: dict[str, str] = {}
    corps = texte
    if texte.startswith("---\n"):
        fin = texte.find("\n---\n", 4)
        if fin != -1:
            for ligne in texte[4:fin].splitlines():
                if ":" in ligne:
                    cle, valeur = ligne.split(":", 1)
                    meta[cle.strip()] = valeur.strip().strip('"\'')
            corps = texte[fin + 5 :]
    slides = [s.strip() for s in re.split(r"(?m)^---\s*$", corps) if s.strip()]
    return meta, slides


def lire_directive(slide: str) -> dict[str, str | bool]:
    resultat: dict[str, str | bool] = {}
    match = DIRECTIVE_RE.search(slide)
    if not match:
        return resultat
    for element in match.group(1).split():
        if "=" in element:
            cle, valeur = element.split("=", 1)
            resultat[cle] = valeur
        else:
            resultat[element.lstrip(".")] = True
    return resultat


def resoudre_image(source: Path, valeur: str | None) -> Path | None:
    if not valeur or valeur.startswith(("http://", "https://", "data:")):
        return None
    chemin = (source.parent / valeur.split("?", 1)[0]).resolve()
    return chemin if chemin.is_file() else None


def image_principale(source: Path, slide: str, directive: dict[str, str | bool]) -> Path | None:
    for cle in ("capture", "image-gauche", "image-droite", "panneau-gauche", "panneau-droite", "bgimage"):
        valeur = directive.get(cle)
        if isinstance(valeur, str):
            image = resoudre_image(source, valeur)
            if image:
                return image
    match = IMAGE_RE.search(slide) or HTML_IMAGE_RE.search(slide)
    return resoudre_image(source, match.group(1)) if match else None


def texte_nettoye(slide: str, garder_notes: bool = False) -> str:
    if not garder_notes:
        slide = NOTES_RE.sub("", slide)
    else:
        slide = re.sub(r"</?(?:details|summary)[^>]*>", "", slide, flags=re.I)
    slide = COMMENT_RE.sub("", slide)
    slide = IMAGE_RE.sub("", slide)
    slide = HTML_IMAGE_RE.sub("", slide)
    slide = re.sub(r"<[^>]+>", "", slide)
    slide = re.sub(r"\[([^]]+)]\([^)]+\)", r"\1", slide)
    return slide.strip()


def texte_simple(texte: str) -> str:
    texte = MARKUP_RE.sub("", texte)
    texte = re.sub(r"\s+", " ", texte)
    return texte.strip()


def police(d, taille: int, gras: bool = False):
    noms = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if gras else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial Bold.ttf" if gras else "/Library/Fonts/Arial.ttf",
    ]
    for nom in noms:
        if Path(nom).is_file():
            return d["ImageFont"].truetype(nom, taille)
    return d["ImageFont"].load_default()


def couvrir(d, image, taille: tuple[int, int]):
    methode = getattr(d["Image"], "Resampling", d["Image"]).LANCZOS
    return d["ImageOps"].fit(image.convert("RGB"), taille, method=methode)


def lignes_ajustees(draw, texte: str, fonte, largeur: int) -> list[str]:
    lignes: list[str] = []
    for paragraphe in texte.splitlines():
        paragraphe = texte_simple(paragraphe)
        if not paragraphe:
            lignes.append("")
            continue
        mots = paragraphe.split()
        courant = mots.pop(0)
        for mot in mots:
            essai = courant + " " + mot
            if draw.textbbox((0, 0), essai, font=fonte)[2] <= largeur:
                courant = essai
            else:
                lignes.append(courant)
                courant = mot
        lignes.append(courant)
    return lignes


def rendre_jpg(d, source: Path, slide: str, numero: int, destination: Path) -> Path:
    directive = lire_directive(slide)
    image_path = image_principale(source, slide, directive)
    toile = d["Image"].new("RGB", (1600, 900), "#101820")
    image = d["Image"].open(image_path) if image_path else None

    if "capture" in directive and image:
        toile = couvrir(d, image, toile.size)
    elif image and ("bgimage" in directive or "panneau-gauche" in directive or "panneau-droite" in directive):
        toile = couvrir(d, image, toile.size)
    elif image:
        cote_gauche = "image-gauche" in directive
        bloc = couvrir(d, image, (800, 900))
        toile.paste(bloc, (0 if cote_gauche else 800, 0))

    if "capture" not in directive:
        dessin = d["ImageDraw"].Draw(toile, "RGBA")
        if "panneau-gauche" in directive:
            zone = (0, 0, 800, 900)
        elif "panneau-droite" in directive:
            zone = (800, 0, 1600, 900)
        elif image and "bgimage" not in directive:
            zone = (800, 0, 1600, 900) if "image-gauche" in directive else (0, 0, 800, 900)
        else:
            zone = (120, 120, 1480, 780)
        dessin.rounded_rectangle(zone, radius=12, fill=(10, 20, 28, 218))
        contenu = texte_nettoye(slide)
        lignes = [l for l in contenu.splitlines() if l.strip()]
        titre = texte_simple(lignes[0]) if lignes else f"Slide {numero}"
        corps = "\n".join(lignes[1:])
        x1, y1, x2, _ = zone
        x, y, largeur = x1 + 55, y1 + 55, x2 - x1 - 110
        titre_font = police(d, 48, True)
        corps_font = police(d, 29)
        for ligne in lignes_ajustees(dessin, titre, titre_font, largeur):
            dessin.text((x, y), ligne, font=titre_font, fill="#22d3c5")
            y += 58
        y += 22
        for ligne in lignes_ajustees(dessin, corps, corps_font, largeur):
            dessin.text((x, y), ligne, font=corps_font, fill="white")
            y += 39
            if y > 825:
                break

    destination.mkdir(parents=True, exist_ok=True)
    resultat = destination / f"slide-{numero:02d}.jpg"
    toile.save(resultat, "JPEG", quality=94, optimize=True)
    if image:
        image.close()
    return resultat


def cellule_sans_bordure(d, cellule, couleur: str = "101820"):
    tc_pr = cellule._tc.get_or_add_tcPr()
    fond = d["OxmlElement"]("w:shd")
    fond.set(d["qn"]("w:fill"), couleur)
    tc_pr.append(fond)
    bordures = d["OxmlElement"]("w:tcBorders")
    for cote in ("top", "left", "bottom", "right", "insideH", "insideV"):
        bordure = d["OxmlElement"](f"w:{cote}")
        bordure.set(d["qn"]("w:val"), "nil")
        bordures.append(bordure)
    tc_pr.append(bordures)


def ajouter_markdown(d, cellule, texte: str):
    for ligne in texte.splitlines():
        brute = ligne.strip()
        if not brute:
            continue
        niveau = len(brute) - len(brute.lstrip("#"))
        brute = brute.lstrip("#> ").rstrip("\\").strip()
        puce = brute.startswith(("- ", "* "))
        if puce:
            brute = brute[2:]
        paragraphe = cellule.add_paragraph(style="List Bullet" if puce else None)
        paragraphe.paragraph_format.space_after = d["Pt"](8)
        taille = 25 if niveau == 1 else 20 if niveau else 15
        morceaux = re.split(r"(\*\*.*?\*\*)", brute)
        for morceau in morceaux:
            if not morceau:
                continue
            gras = morceau.startswith("**") and morceau.endswith("**")
            texte_run = morceau[2:-2] if gras else morceau.replace("*", "")
            run = paragraphe.add_run(texte_run)
            run.bold = gras or bool(niveau)
            run.font.size = d["Pt"](taille)
            run.font.name = "Arial"
            run.font.color.rgb = d["RGBColor"](34, 211, 197) if gras else d["RGBColor"](255, 255, 255)


def configurer_section(d, section):
    section.orientation = d["WD_ORIENT"].LANDSCAPE
    section.page_width = d["Inches"](13.333)
    section.page_height = d["Inches"](7.5)
    section.top_margin = d["Inches"](0.3)
    section.bottom_margin = d["Inches"](0.3)
    section.left_margin = d["Inches"](0.3)
    section.right_margin = d["Inches"](0.3)
    section.header_distance = d["Inches"](0)
    section.footer_distance = d["Inches"](0)


def ajouter_slide_native(d, document, source: Path, slide: str, notes: bool):
    directive = lire_directive(slide)
    image = image_principale(source, slide, directive)
    table = document.add_table(rows=1, cols=2 if image else 1)
    table.autofit = False
    cellules = table.rows[0].cells
    for cellule in cellules:
        cellule.vertical_alignment = d["WD_CELL_VERTICAL_ALIGNMENT"].CENTER
        cellule_sans_bordure(d, cellule)
    texte_cellule = cellules[1] if image and "image-gauche" in directive else cellules[0]
    image_cellule = cellules[0] if image and "image-gauche" in directive else (cellules[1] if image else None)
    ajouter_markdown(d, texte_cellule, texte_nettoye(slide, notes))
    if image_cellule and image:
        p = image_cellule.paragraphs[0]
        p.alignment = d["WD_ALIGN_PARAGRAPH"].CENTER
        with d["Image"].open(image) as visuel:
            ratio = visuel.width / visuel.height
        largeur, hauteur = 5.95, 6.65
        if largeur / hauteur > ratio:
            largeur = hauteur * ratio
        else:
            hauteur = largeur / ratio
        p.add_run().add_picture(str(image), width=d["Inches"](largeur), height=d["Inches"](hauteur))


def convertir(source: Path, sortie: Path, garder_jpg: bool, notes: bool):
    d = dependances()
    meta, slides = lire_deck(source)
    if not slides:
        raise SystemExit(f"Aucune slide trouvee dans {source}")
    sortie.parent.mkdir(parents=True, exist_ok=True)
    dossier_jpg = sortie.with_name(sortie.stem + "-jpg")
    temporaire = None
    if not garder_jpg:
        temporaire = tempfile.TemporaryDirectory(prefix="export-docx-")
        dossier_jpg = Path(temporaire.name)

    document = d["Document"]()
    configurer_section(d, document.sections[0])
    document.core_properties.title = meta.get("title", source.parent.name)
    document.core_properties.subject = "Cours exporte depuis Hugo/WebSlides"

    for numero, slide in enumerate(slides, 1):
        if numero > 1:
            document.add_page_break()
        directive = lire_directive(slide)
        complexe = any(cle in directive for cle in ("capture", "panneau-gauche", "panneau-droite", "bgimage"))
        complexe = complexe or "<video" in slide or "{{<" in slide
        if complexe:
            jpg = rendre_jpg(d, source, slide, numero, dossier_jpg)
            p = document.add_paragraph()
            p.alignment = d["WD_ALIGN_PARAGRAPH"].CENTER
            p.paragraph_format.space_after = d["Pt"](0)
            p.add_run().add_picture(str(jpg), width=d["Inches"](12.68), height=d["Inches"](7.13))
        else:
            ajouter_slide_native(d, document, source, slide, notes)

    document.save(sortie)
    if temporaire:
        temporaire.cleanup()
    print(f"DOCX cree : {sortie}")
    if garder_jpg:
        print(f"JPG de repli : {dossier_jpg}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="fichier content/.../index.md")
    parser.add_argument("-o", "--output", type=Path, help="fichier .docx de destination")
    parser.add_argument("--keep-jpg", action="store_true", help="conserver les pages JPG de repli")
    parser.add_argument("--notes", action="store_true", help="inclure les notes enseignant dans les pages editables")
    args = parser.parse_args()
    source = args.source.resolve()
    if not source.is_file() or source.suffix.lower() != ".md":
        parser.error("la source doit etre un fichier Markdown existant")
    sortie = args.output or Path("content-offline") / f"{source.parent.name}.docx"
    if sortie.suffix.lower() != ".docx":
        parser.error("la destination doit se terminer par .docx")
    convertir(source, sortie.resolve(), args.keep_jpg, args.notes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
