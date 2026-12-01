#!/usr/bin/env python3
"""
Éditeur Markdown local pour le cours (Hugo + WebSlides)
=======================================================

Lancement, depuis le dossier du site (celui qui contient « content/ ») :

    python3 editeur.py

… à côté de « hugo server » (dans un autre terminal). Aucune installation :
uniquement la bibliothèque standard de Python 3.

- Le crayon ✎ de la boîte à outils (coin haut-droit) ouvre la page d'édition
  du fichier .md de la page affichée, directement sur la slide courante.
- « Enregistrer » écrit le fichier : Hugo reconstruit le site tout seul.
- Avant chaque enregistrement, l'ancienne version est copiée dans
  « .sauvegardes-editeur/ » (à la racine du site, hors de content/).

Le serveur n'écoute que sur 127.0.0.1 : il n'est pas accessible depuis
le réseau. Par défaut il utilise le port de Hugo + 2 (1313 → 1315).
Si Hugo tourne sur un autre port P, lancer :  python3 editeur.py --port P+2
"""

import argparse
import datetime
import json
import os
import shutil
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RACINE = Path(__file__).resolve().parent
CONTENU = RACINE / "content"
SAUVEGARDES = RACINE / ".sauvegardes-editeur"
HOTES_LOCAUX = ("localhost", "127.0.0.1", "[::1]")


def resoudre(rel):
    """Chemin relatif à content/ -> chemin absolu, en refusant tout ce qui sort de content/."""
    if not rel:
        raise ValueError("fichier manquant")
    p = (CONTENU / rel.replace("\\", "/")).resolve()
    if CONTENU not in p.parents:
        raise ValueError("fichier hors de content/")
    if p.suffix.lower() not in (".md", ".markdown"):
        raise ValueError("seuls les fichiers Markdown sont modifiables")
    if not p.is_file():
        raise ValueError("fichier introuvable : " + rel)
    return p


def version(p):
    return str(p.stat().st_mtime_ns)


def url_locale(u):
    try:
        h = urllib.parse.urlsplit(u)
    except ValueError:
        return False
    return h.scheme in ("http", "https") and (h.hostname or "") in ("localhost", "127.0.0.1", "::1")


def sauvegarder(p):
    """Copie la version actuelle dans .sauvegardes-editeur/ (10 dernières versions par fichier)."""
    rel = p.relative_to(CONTENU)
    dossier = SAUVEGARDES / rel.parent
    dossier.mkdir(parents=True, exist_ok=True)
    horodatage = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(p, dossier / f"{rel.name}.{horodatage}")
    anciennes = sorted(dossier.glob(rel.name + ".*"))
    for vieux in anciennes[:-10]:
        vieux.unlink(missing_ok=True)


def ecrire(p, contenu):
    # conserve les fins de ligne Windows si le fichier d'origine en avait
    if b"\r\n" in p.read_bytes():
        contenu = contenu.replace("\r\n", "\n").replace("\n", "\r\n")
    donnees = contenu.encode("utf-8")
    SAUVEGARDES.mkdir(exist_ok=True)
    tmp = SAUVEGARDES / ".en-cours.tmp"
    try:
        tmp.write_bytes(donnees)
        os.replace(tmp, p)              # écriture atomique : Hugo ne voit jamais un fichier à moitié écrit
    except OSError:
        p.write_bytes(donnees)


class Gestionnaire(BaseHTTPRequestHandler):
    server_version = "EditeurCours/1.0"

    # --- réponses -----------------------------------------------------------
    def envoyer(self, code, corps, type_="application/json; charset=utf-8", cors=False):
        if isinstance(corps, (dict, list)):
            corps = json.dumps(corps, ensure_ascii=False)
        donnees = corps.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", type_)
        self.send_header("Content-Length", str(len(donnees)))
        self.send_header("Cache-Control", "no-store")
        if cors:
            self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(donnees)

    def erreur(self, code, message):
        self.envoyer(code, {"erreur": message})

    def hote_valide(self):
        # protège contre le « DNS rebinding » : seules les requêtes adressées à localhost passent
        hote = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return hote in HOTES_LOCAUX

    def log_message(self, fmt, *args):
        if self.command == "POST":
            sys.stderr.write("  %s\n" % (fmt % args))

    # --- routes -------------------------------------------------------------
    def do_GET(self):
        if not self.hote_valide():
            return self.erreur(403, "hôte refusé")
        url = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(url.query))

        if url.path == "/ping":
            return self.envoyer(200, {"ok": True}, cors=True)

        if url.path == "/api/fichier":
            try:
                p = resoudre(q.get("fichier", ""))
            except ValueError as e:
                return self.erreur(404, str(e))
            return self.envoyer(200, {"contenu": p.read_text("utf-8"), "version": version(p)})

        if url.path == "/editer":
            retour = q.get("retour", "")
            config = {
                "fichier": q.get("fichier", ""),
                "slide": int(q.get("slide", "0") or 0) if q.get("slide", "0").isdigit() else 0,
                "retour": retour if url_locale(retour) else "",
                "ancre": q.get("ancre") == "1",
            }
            page = PAGE.replace("__CONFIG__", json.dumps(config, ensure_ascii=False).replace("</", "<\\/"))
            return self.envoyer(200, page, "text/html; charset=utf-8")

        self.erreur(404, "page inconnue")

    def do_POST(self):
        if not self.hote_valide():
            return self.erreur(403, "hôte refusé")
        # en-tête personnalisé : un autre site ne peut pas l'envoyer (pas de CORS accordé)
        if self.headers.get("X-Editeur") != "1":
            return self.erreur(403, "requête refusée")
        if urllib.parse.urlsplit(self.path).path != "/api/fichier":
            return self.erreur(404, "page inconnue")
        try:
            n = int(self.headers.get("Content-Length", "0"))
            donnees = json.loads(self.rfile.read(n).decode("utf-8"))
            p = resoudre(donnees.get("fichier", ""))
            contenu = donnees["contenu"]
        except (ValueError, KeyError, json.JSONDecodeError) as e:
            return self.erreur(400, str(e))

        if not donnees.get("forcer") and donnees.get("version") != version(p):
            return self.erreur(409, "Le fichier a été modifié ailleurs depuis son ouverture.")

        sauvegarder(p)
        ecrire(p, contenu)
        return self.envoyer(200, {"ok": True, "version": version(p)})


PAGE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Édition</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/easymde@2/dist/easymde.min.css">
<script src="https://cdn.jsdelivr.net/npm/easymde@2/dist/easymde.min.js"></script>
<style>
  :root { --accent: #5cc3b8; --fond: #1e2026; }
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; font: 14px/1.4 Roboto, system-ui, sans-serif; background: #f4f5f7; }
  header {
    position: sticky; top: 0; z-index: 20; display: flex; align-items: center; gap: 10px;
    padding: 8px 14px; background: var(--fond); color: #f0f0f2;
  }
  header .titre { font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  header .fichier { color: #b9bcc6; font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  header .slide { color: var(--accent); font-weight: 700; font-size: 12px; letter-spacing: .06em; text-transform: uppercase; white-space: nowrap; }
  header .espace { flex: 1; }
  header .etat { font-size: 12px; color: #b9bcc6; white-space: nowrap; }
  header .etat.erreur { color: #ff8a80; }
  header .etat.ok { color: var(--accent); }
  button {
    font: 600 13px/1 Roboto, system-ui, sans-serif; border: 0; border-radius: 999px;
    padding: 8px 14px; cursor: pointer; background: rgba(255,255,255,.12); color: inherit; white-space: nowrap;
  }
  button:hover { background: rgba(255,255,255,.22); }
  button.principal { background: var(--accent); color: #10302c; }
  button.principal:hover { filter: brightness(1.08); }
  button[hidden] { display: none; }
  main { padding: 10px 14px 14px; }
  .EasyMDEContainer .CodeMirror { height: calc(100vh - 120px); font-size: 15px; }
  .EasyMDEContainer .editor-toolbar { background: #fff; position: sticky; top: 50px; z-index: 10; }
  .CodeMirror .slide-courante { background: rgba(92,195,184,.10); }
  .CodeMirror .ligne-separateur { background: rgba(30,32,38,.08); }
  .CodeMirror .ligne-separateur .cm-hr { color: #c0392b; font-weight: 700; }
  textarea#source { width: 100%; height: calc(100vh - 80px); font: 15px/1.5 ui-monospace, Menlo, monospace; padding: 12px; }
</style>
</head>
<body>
<header>
  <div style="min-width:0">
    <div class="titre">✎ Édition</div>
    <div class="fichier" id="nom-fichier"></div>
  </div>
  <span class="slide" id="num-slide"></span>
  <span class="espace"></span>
  <span class="etat" id="etat"></span>
  <button type="button" id="b-forcer" hidden>Écraser quand même</button>
  <button type="button" id="b-annuler" title="Revenir sans enregistrer (Échap)">Annuler</button>
  <button type="button" id="b-enregistrer" title="Ctrl/⌘ + S">Enregistrer</button>
  <button type="button" id="b-revenir" class="principal" title="Ctrl/⌘ + Entrée">Enregistrer et revenir</button>
</header>
<main><textarea id="source"></textarea></main>
<script>
const CONFIG = __CONFIG__;
const $ = (id) => document.getElementById(id);
let version = null, modifie = false, editeur = null, cm = null, debuts = [0], marquees = [];

function etat(texte, classe) { const e = $("etat"); e.textContent = texte; e.className = "etat " + (classe || ""); }
function texte() { return editeur ? editeur.value() : $("source").value; }

/* Découpage identique à Hugo : une slide = un bloc entre deux lignes « --- »
   (hors front matter et blocs de code). Renvoie le n° de ligne du début de chaque slide. */
function calculerDebuts(t) {
  const L = t.split("\n"); let i = 0; const res = [];
  if (/^(---|\+\+\+)\s*$/.test(L[0] || "")) {
    const d = L[0].trim(); i = 1;
    while (i < L.length && L[i].trim() !== d) i++;
    i++;
  }
  res.push(i);
  let bloc = null, precedenteVide = true;
  for (; i < L.length; i++) {
    const l = L[i], f = l.match(/^\s{0,3}(`{3,}|~{3,})/);
    if (bloc) { if (f && f[1][0] === bloc[0] && f[1].length >= bloc.length) bloc = null; continue; }
    if (f) { bloc = f[1]; precedenteVide = false; continue; }
    const hr = /^\s{0,3}(\*\s*){3,}$|^\s{0,3}(_\s*){3,}$/.test(l) ||
               (precedenteVide && /^\s{0,3}(-\s*){3,}$/.test(l));   // « --- » sous du texte = titre
    if (hr) res.push(i + 1);
    precedenteVide = l.trim() === "";
  }
  return res;
}
function slideDeLigne(n) { let s = 1; for (let k = 1; k < debuts.length; k++) if (n >= debuts[k] - 1) s = k + 1; return s; }

function surligner() {
  if (!cm) return;
  cm.operation(() => {
    marquees.forEach((m) => cm.removeLineClass(m.l, "background", m.c)); marquees = [];
    const ligne = cm.getCursor().line, s = slideDeLigne(ligne);
    const de = debuts[s - 1], a = (debuts[s] !== undefined ? debuts[s] - 2 : cm.lineCount() - 1);
    for (let l = de; l <= a; l++) { cm.addLineClass(l, "background", "slide-courante"); marquees.push({ l, c: "slide-courante" }); }
    debuts.slice(1).forEach((d) => { cm.addLineClass(d - 1, "background", "ligne-separateur"); marquees.push({ l: d - 1, c: "ligne-separateur" }); });
  });
  majNumero();
}
function slideCourante() {
  if (cm) return slideDeLigne(cm.getCursor().line);
  const ta = $("source"); return slideDeLigne(ta.value.slice(0, ta.selectionStart).split("\n").length - 1);
}
function majNumero() {
  $("num-slide").textContent = "Slide " + slideCourante() + " / " + debuts.length;
}

function allerASlide(n) {
  n = Math.max(1, Math.min(n || 1, debuts.length));
  let ligne = debuts[n - 1];
  // saute les lignes vides et les commentaires de repérage « <!-- ==== SLIDE … ==== --> »
  const L = texte().split("\n");
  while (ligne < L.length - 1 && (L[ligne].trim() === "" || /^<!--\s*=+/.test(L[ligne].trim()))) ligne++;
  if (cm) {
    cm.focus(); cm.setCursor({ line: ligne, ch: 0 });
    const y = cm.charCoords({ line: debuts[n - 1], ch: 0 }, "local").top;
    cm.scrollTo(null, Math.max(0, y - 20));
  } else {
    const ta = $("source"), pos = L.slice(0, ligne).join("\n").length + (ligne ? 1 : 0);
    ta.focus(); ta.setSelectionRange(pos, pos);
    ta.scrollTop = ligne * parseFloat(getComputedStyle(ta).lineHeight) - 20;
  }
}

function urlRetour() {
  if (!CONFIG.retour) return null;
  return CONFIG.retour + (CONFIG.ancre ? "#slide=" + slideCourante() : "");
}
function revenir() { const u = urlRetour(); if (u) location.href = u; else history.back(); }

async function enregistrer(forcer) {
  etat("Enregistrement…");
  try {
    const r = await fetch("/api/fichier", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Editeur": "1" },
      body: JSON.stringify({ fichier: CONFIG.fichier, contenu: texte(), version, forcer: !!forcer }),
    });
    const d = await r.json();
    if (r.status === 409) {
      etat(d.erreur + " ", "erreur"); $("b-forcer").hidden = false; return false;
    }
    if (!r.ok) { etat("Erreur : " + d.erreur, "erreur"); return false; }
    version = d.version; modifie = false; $("b-forcer").hidden = true;
    etat("Enregistré à " + new Date().toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit", second: "2-digit" }), "ok");
    return true;
  } catch (e) {
    etat("Serveur injoignable (editeur.py est-il lancé ?)", "erreur"); return false;
  }
}

async function demarrer() {
  $("nom-fichier").textContent = "content/" + CONFIG.fichier;
  let d;
  try {
    const r = await fetch("/api/fichier?fichier=" + encodeURIComponent(CONFIG.fichier), { cache: "no-store" });
    d = await r.json();
    if (!r.ok) throw new Error(d.erreur);
  } catch (e) { etat("Impossible d'ouvrir le fichier : " + e.message, "erreur"); return; }
  version = d.version;
  const contenu = d.contenu.replace(/\r\n/g, "\n");
  $("source").value = contenu;
  debuts = calculerDebuts(contenu);

  if (window.EasyMDE) {
    editeur = new EasyMDE({
      element: $("source"), spellChecker: false, nativeSpellcheck: true, autofocus: true,
      forceSync: true, status: false, autoDownloadFontAwesome: true, indentWithTabs: false, tabSize: 2,
      toolbar: ["bold", "italic", "heading", "|", "quote", "unordered-list", "ordered-list", "|",
                "link", "image", "code", "table", "horizontal-rule", "|", "preview", "side-by-side", "fullscreen", "|", "undo", "redo"],
    });
    cm = editeur.codemirror;
    let minuterie;
    cm.on("change", () => {
      modifie = true; etat("Modifications non enregistrées");
      clearTimeout(minuterie); minuterie = setTimeout(() => { debuts = calculerDebuts(texte()); surligner(); }, 250);
    });
    cm.on("cursorActivity", surligner);
    surligner();
  } else {
    // pas d'accès au CDN : simple zone de texte
    const ta = $("source");
    ta.addEventListener("input", () => { modifie = true; etat("Modifications non enregistrées"); debuts = calculerDebuts(ta.value); majNumero(); });
    ta.addEventListener("keyup", majNumero); ta.addEventListener("click", majNumero);
  }
  allerASlide(CONFIG.slide || 1);
  majNumero();
}

$("b-enregistrer").onclick = () => enregistrer();
$("b-revenir").onclick = async () => { if (!modifie || await enregistrer()) revenir(); };
$("b-forcer").onclick = async () => { if (await enregistrer(true)) etat("Enregistré (version externe écrasée)", "ok"); };
$("b-annuler").onclick = () => { if (!modifie || confirm("Quitter sans enregistrer les modifications ?")) { modifie = false; revenir(); } };
document.addEventListener("keydown", (e) => {
  const mod = e.ctrlKey || e.metaKey;
  if (mod && e.key.toLowerCase() === "s") { e.preventDefault(); enregistrer(); }
  else if (mod && e.key === "Enter") { e.preventDefault(); $("b-revenir").click(); }
  else if (e.key === "Escape" && !document.querySelector(".editor-preview-active, .editor-preview-active-side, .CodeMirror-fullscreen")) { $("b-annuler").click(); }
});
window.addEventListener("beforeunload", (e) => { if (modifie) { e.preventDefault(); e.returnValue = ""; } });
demarrer();
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description="Éditeur Markdown local pour le cours Hugo.")
    ap.add_argument("--port", type=int, default=1315, help="port de l'éditeur = port de Hugo + 2 (défaut : 1315)")
    args = ap.parse_args()
    if not CONTENU.is_dir():
        sys.exit(f"Dossier introuvable : {CONTENU}\nPlacez editeur.py à la racine du site Hugo (à côté de content/).")
    serveur = ThreadingHTTPServer(("127.0.0.1", args.port), Gestionnaire)
    print(f"✎ Éditeur du cours prêt sur http://localhost:{args.port}  (dossier : {CONTENU})")
    print(f"  Hugo doit tourner sur le port {args.port - 2}. Ctrl+C pour arrêter.")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nÉditeur arrêté.")


if __name__ == "__main__":
    main()
