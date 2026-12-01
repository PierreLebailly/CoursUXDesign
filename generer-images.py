#!/usr/bin/env python3
"""
Génère les images des slides à partir des blocs « Prompt image » des notes.

Pour chaque slide qui contient, dans ses notes :
    **Prompt image**
    Fichier : `images/s04.jpg` · format 16:9
    <le prompt>
le script appelle l'API d'images choisie et enregistre le résultat dans le dossier images/
du sujet. Hugo l'affiche ensuite automatiquement sur la bonne slide.

Utilisation (depuis le dossier du projet) :
    export GEMINI_API_KEY="..."            # ou OPENAI_API_KEY="..."
    python3 generer-images.py --liste                      # voir ce qui sera généré, sans rien appeler
    python3 generer-images.py --fournisseur gemini         # générer toutes les images manquantes
    python3 generer-images.py --fournisseur openai --sujet 05-anthropomorphisme
    python3 generer-images.py --fournisseur gemini --slide 4 --sujet 02-faut-il-de-l-ia --remplacer

Les images déjà présentes ne sont jamais écrasées, sauf avec --remplacer.
Aucune dépendance : uniquement la bibliothèque standard de Python 3.
"""
import argparse, base64, json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path

RACINE = Path(__file__).resolve().parent
CONTENU = RACINE / "content"

# Modèles (modifiables ici si un fournisseur change de nom de modèle)
GEMINI_MODELE = "gemini-2.5-flash-image"
OPENAI_MODELE = "gpt-image-2"

BLOC = re.compile(
    r"\*\*Prompt image\*\*\s*\n+\s*Fichier\s*:\s*`images/(?P<fichier>s\d+)\.[a-z]+`[^\n]*\n+(?P<prompt>.+?)\s*(?=\n\s*\n|\n</details>|\Z)",
    re.S)


def trouver_prompts():
    for md in sorted(CONTENU.rglob("index.md")):
        texte = md.read_text(encoding="utf-8")
        for m in BLOC.finditer(texte):
            yield {"sujet": md.parent.name, "chemin": md.parent.relative_to(CONTENU),
                   "dossier": md.parent / "images", "nom": m.group("fichier"),
                   "prompt": " ".join(m.group("prompt").split())}


def deja_present(p):
    return any(p["dossier"].glob(p["nom"] + ".*"))


def appel(url, corps, entetes):
    req = urllib.request.Request(url, data=json.dumps(corps).encode(), headers={"Content-Type": "application/json", **entetes})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def gemini(prompt):
    cle = os.environ.get("GEMINI_API_KEY") or sys.exit("Définissez GEMINI_API_KEY (clé sur https://aistudio.google.com/apikey).")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODELE}:generateContent"
    rep = appel(url, {"contents": [{"parts": [{"text": prompt}]}],
                      "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}},
                {"x-goog-api-key": cle})
    for part in rep["candidates"][0]["content"]["parts"]:
        if "inlineData" in part:
            return base64.b64decode(part["inlineData"]["data"])
    raise RuntimeError("Réponse sans image : " + json.dumps(rep)[:300])


def openai(prompt):
    cle = os.environ.get("OPENAI_API_KEY") or sys.exit("Définissez OPENAI_API_KEY (clé sur https://platform.openai.com/api-keys).")
    # Format paysage ; la slide recadre automatiquement (object-fit: cover).
    rep = appel("https://api.openai.com/v1/images/generations",
                {"model": OPENAI_MODELE, "prompt": prompt, "size": "1536x1024", "n": 1},
                {"Authorization": f"Bearer {cle}"})
    return base64.b64decode(rep["data"][0]["b64_json"])


def extension(octets):
    if octets[:8] == b"\x89PNG\r\n\x1a\n": return ".png"
    if octets[:4] == b"RIFF" and octets[8:12] == b"WEBP": return ".webp"
    return ".jpeg"


def main():
    ap = argparse.ArgumentParser(description="Génère les images des slides à partir des prompts des notes.")
    ap.add_argument("--fournisseur", choices=["gemini", "openai"], help="API à utiliser")
    ap.add_argument("--liste", action="store_true", help="afficher les prompts trouvés sans rien générer")
    ap.add_argument("--sujet", help="limiter à un dossier, ex. 05-anthropomorphisme")
    ap.add_argument("--slide", type=int, help="limiter à un numéro de slide")
    ap.add_argument("--remplacer", action="store_true", help="régénérer même si l'image existe déjà")
    ap.add_argument("--pause", type=float, default=4, help="secondes entre deux appels (défaut 4)")
    a = ap.parse_args()

    taches = [p for p in trouver_prompts()
              if (not a.sujet or p["sujet"] == a.sujet) and (not a.slide or p["nom"] == f"s{a.slide:02d}")]
    if not taches:
        sys.exit("Aucun bloc « Prompt image » trouvé avec ces filtres.")

    if a.liste or not a.fournisseur:
        for p in taches:
            etat = "présente " if deja_present(p) else "à générer"
            print(f"[{etat}] {p['chemin']}/images/{p['nom']}  ·  {p['prompt'][:90]}…")
        manquantes = sum(not deja_present(p) for p in taches)
        print(f"\n{len(taches)} prompts, {manquantes} image(s) à générer.")
        if not a.fournisseur:
            print("Ajoutez --fournisseur gemini ou --fournisseur openai pour lancer la génération.")
        return

    generer = gemini if a.fournisseur == "gemini" else openai
    faites = erreurs = 0
    for i, p in enumerate(taches, 1):
        if deja_present(p) and not a.remplacer:
            continue
        print(f"({i}/{len(taches)}) {p['chemin']}/images/{p['nom']} … ", end="", flush=True)
        for essai in range(3):
            try:
                octets = generer(p["prompt"])
                p["dossier"].mkdir(parents=True, exist_ok=True)
                for ancien in p["dossier"].glob(p["nom"] + ".*"):
                    ancien.unlink()
                cible = p["dossier"] / (p["nom"] + extension(octets))
                cible.write_bytes(octets)
                print(f"ok ({cible.name}, {len(octets) // 1024} Ko)")
                faites += 1
                break
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors="replace")[:300]
                if e.code in (429, 500, 503) and essai < 2:
                    time.sleep(20 * (essai + 1)); continue
                print(f"erreur HTTP {e.code} : {msg}"); erreurs += 1; break
            except Exception as e:
                if essai < 2:
                    time.sleep(10); continue
                print(f"erreur : {e}"); erreurs += 1
        time.sleep(a.pause)
    print(f"\nTerminé : {faites} image(s) générée(s), {erreurs} erreur(s).")


if __name__ == "__main__":
    main()
