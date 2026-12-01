#!/usr/bin/env python3
"""
Lanceur de hugo server avec mise à jour fiable en temps réel.

Pourquoi : sur certains Mac, hugo server détecte les modifications mais continue de servir
l'ancien contenu jusqu'à son redémarrage. Ce lanceur surveille lui-même content/, layouts/,
static/ et hugo.toml, et relance Hugo dès qu'un fichier change. La page ouverte se recharge
toute seule (en restant sur la même slide) grâce au partial « rechargement.html ».

Il intègre aussi l'ÉDITEUR MARKDOWN : le crayon ✎ de la boîte à outils (coin haut-droit,
uniquement avec ce serveur) ouvre le fichier .md de la page sur la slide affichée.
« Enregistrer » écrit le fichier, Hugo est relancé, et l'on revient à la slide à jour.
Avant chaque enregistrement, l'ancienne version est copiée dans .sauvegardes-editeur/
(10 dernières versions par fichier). Éditeur et API d'état écoutent sur le port + 1,
uniquement en local (127.0.0.1).

Utilisation (depuis le dossier du projet) :
    python3 serveurHugoUX.py              # http://localhost:1313/
    python3 serveurHugoUX.py --port 1414
Si le port (ou le port + 1 de l'éditeur) est déjà pris, par exemple par un autre cours
déjà lancé, le serveur essaie automatiquement le port + 10, puis + 20, etc.
(1313 → 1323 → 1333…). L'adresse retenue est affichée au démarrage.
Arrêt : Ctrl+C.
"""
import argparse, datetime, json, os, shutil, signal, socket, subprocess, sys, threading, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

RACINE = Path(__file__).resolve().parent
SURVEILLES = ["content", "layouts", "static", "assets", "data", "i18n", "hugo.toml"]
IGNORES = {".DS_Store"}
FICHIER_ETAT = RACINE / "etat-session.json"
CONTENU = RACINE / "content"
SAUVEGARDES = RACINE / ".sauvegardes-editeur"
HOTES_LOCAUX = ("localhost", "127.0.0.1", "[::1]")

# Compteur de relances de Hugo : l'éditeur attend la relance qui suit un enregistrement
RELANCES = {"n": 0}
RELANCES_COND = threading.Condition()


def signaler_relance():
    with RELANCES_COND:
        RELANCES["n"] += 1
        RELANCES_COND.notify_all()


# ---------------------------------------------------------------------------
# Éditeur Markdown
# ---------------------------------------------------------------------------
def fichier_md(rel):
    """Chemin relatif à content/ -> chemin absolu, en refusant tout ce qui sort de content/."""
    if not rel:
        raise ValueError("fichier manquant")
    p = (CONTENU / rel.replace("\\", "/")).resolve()
    if CONTENU.resolve() not in p.parents:
        raise ValueError("fichier hors de content/")
    if p.suffix.lower() not in (".md", ".markdown"):
        raise ValueError("seuls les fichiers Markdown sont modifiables")
    if not p.is_file():
        raise ValueError("fichier introuvable : " + rel)
    return p


def version_md(p):
    return str(p.stat().st_mtime_ns)


def url_locale(u):
    try:
        h = urlsplit(u)
    except ValueError:
        return False
    return h.scheme in ("http", "https") and (h.hostname or "") in ("localhost", "127.0.0.1", "::1")


def sauvegarder_md(p):
    """Copie la version actuelle dans .sauvegardes-editeur/ (10 dernières versions par fichier)."""
    rel = p.relative_to(CONTENU.resolve())
    dossier = SAUVEGARDES / rel.parent
    dossier.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, dossier / f"{rel.name}.{datetime.datetime.now():%Y%m%d-%H%M%S}")
    for vieux in sorted(dossier.glob(rel.name + ".*"))[:-10]:
        vieux.unlink(missing_ok=True)


def ecrire_md(p, contenu):
    if b"\r\n" in p.read_bytes():                       # conserve les fins de ligne Windows
        contenu = contenu.replace("\r\n", "\n").replace("\n", "\r\n")
    donnees = contenu.encode("utf-8")
    SAUVEGARDES.mkdir(exist_ok=True)
    tmp = SAUVEGARDES / ".en-cours.tmp"
    try:
        tmp.write_bytes(donnees)
        os.replace(tmp, p)                                # écriture atomique
    except OSError:
        p.write_bytes(donnees)


def attendre_hugo(port_site, n_avant, delai=25):
    """Attend que Hugo ait été relancé après l'enregistrement, puis qu'il réponde à nouveau."""
    limite = time.time() + delai
    with RELANCES_COND:
        RELANCES_COND.wait_for(lambda: RELANCES["n"] > n_avant, timeout=max(0, limite - time.time()))
    while time.time() < limite:
        try:
            with socket.create_connection(("127.0.0.1", port_site), timeout=0.3):
                return True
        except OSError:
            time.sleep(0.2)
    return False


def chemin_local(valeur):
    """Valide une URL interne au cours, sans hôte ni protocole."""
    if not isinstance(valeur, str) or not valeur.startswith("/") or valeur.startswith("//") or len(valeur) > 500:
        return None
    if any(ord(c) < 32 or c == "\\" for c in valeur):
        return None
    morceaux = urlsplit(valeur)
    if morceaux.scheme or morceaux.netloc:
        return None
    return valeur


class EtatSession:
    def __init__(self):
        self.verrou = threading.Lock()
        self.demarrage = uuid.uuid4().hex
        self.donnees = {"derniere_page": None, "speaker": {}}
        self.charger()
        if not FICHIER_ETAT.exists():
            self.ecrire()

    def charger(self):
        try:
            brut = json.loads(FICHIER_ETAT.read_text(encoding="utf-8"))
        except (FileNotFoundError, OSError, json.JSONDecodeError):
            return
        page = chemin_local(brut.get("derniere_page"))
        speaker = brut.get("speaker")
        if page:
            self.donnees["derniere_page"] = page
        if not isinstance(speaker, dict):
            return
        for deck, slides in speaker.items():
            deck_valide = chemin_local(deck)
            if not deck_valide or not isinstance(slides, dict):
                continue
            positions = {}
            for slide, position in slides.items():
                try:
                    numero = int(slide)
                except (TypeError, ValueError):
                    continue
                if 1 <= numero <= 10000 and type(position) is int and 0 <= position <= 10_000_000:
                    positions[str(numero)] = position
            if positions:
                self.donnees["speaker"][deck_valide] = positions

    def ecrire(self):
        temporaire = FICHIER_ETAT.with_suffix(".json.tmp")
        temporaire.write_text(json.dumps(self.donnees, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(temporaire, FICHIER_ETAT)

    def lire(self):
        with self.verrou:
            return {"demarrage": self.demarrage, **json.loads(json.dumps(self.donnees))}

    def modifier(self, charge):
        if not isinstance(charge, dict):
            return False
        with self.verrou:
            if "derniere_page" in charge:
                page = chemin_local(charge["derniere_page"])
                if not page:
                    return False
                self.donnees["derniere_page"] = page
            elif "speaker" in charge:
                speaker = charge["speaker"]
                if not isinstance(speaker, dict):
                    return False
                deck = chemin_local(speaker.get("deck"))
                slide = speaker.get("slide")
                position = speaker.get("position")
                if not deck or type(slide) is not int or not 1 <= slide <= 10000:
                    return False
                if type(position) is not int or not 0 <= position <= 10_000_000:
                    return False
                self.donnees["speaker"].setdefault(deck, {})[str(slide)] = position
            else:
                return False
            self.ecrire()
        return True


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
  header:focus { outline: none; }
  header .etat kbd { font: 600 11px/1 Roboto, system-ui, sans-serif; border: 1px solid #5b5f6b; border-bottom-width: 2px;
                     border-radius: 4px; padding: 1px 5px; color: #f0f0f2; }
  /* Fenêtre « Voulez-vous enregistrer ? » */
  dialog#quitter { border: 0; border-radius: 14px; padding: 22px 24px 18px; width: min(380px, calc(100vw - 32px));
                   background: var(--fond); color: #f0f0f2; box-shadow: 0 20px 60px rgba(0,0,0,.45); }
  dialog#quitter::backdrop { background: rgba(20,22,28,.55); backdrop-filter: blur(2px); }
  dialog#quitter form { margin: 0; }
  dialog#quitter .q-titre { font-size: 17px; font-weight: 700; margin: 0 0 6px; }
  dialog#quitter .q-texte { color: #b9bcc6; margin: 0 0 20px; }
  dialog#quitter .q-boutons { display: flex; justify-content: flex-end; gap: 10px; }
  dialog#quitter button { padding: 9px 18px; }
  dialog#quitter button.principal:focus { outline: 2px solid #fff; outline-offset: 2px; }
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
  <button type="button" id="b-annuler" title="Quitter l'édition (Q, ou Échap puis Q)">Annuler</button>
  <button type="button" id="b-enregistrer" title="Ctrl/⌘ + S">Enregistrer</button>
  <button type="button" id="b-revenir" class="principal" title="Ctrl/⌘ + Entrée">Enregistrer et revenir</button>
</header>
<main><textarea id="source"></textarea></main>
<dialog id="quitter">
  <form method="dialog">
    <p class="q-titre">Voulez-vous enregistrer ?</p>
    <p class="q-texte">Le fichier a été modifié depuis le dernier enregistrement.</p>
    <div class="q-boutons">
      <button type="submit" value="annuler">Annuler</button>
      <button type="submit" value="enregistrer" class="principal" autofocus>Enregistrer</button>
    </div>
  </form>
</dialog>
<script>
const CONFIG = __CONFIG__;
const $ = (id) => document.getElementById(id);
let version = null, modifie = false, editeur = null, cm = null, debuts = [0], marquees = [];
let texteEnregistre = "";            // contenu au chargement / au dernier enregistrement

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
/* Mode « nouvel onglet » : la présentation (onglet d'origine) se recharge d'elle-même
   après chaque relance de Hugo ; on l'amène en plus sur la slide en cours d'édition. */
function suivreSlide() {
  const u = urlRetour();
  if (!CONFIG.onglet || !CONFIG.ancre || !u || !window.opener || window.opener.closed) return;
  try { window.opener.location.href = u; } catch (e) {}
}
function revenir() {
  const u = urlRetour();
  if (CONFIG.onglet && window.opener && !window.opener.closed) {
    suivreSlide();
    try { window.opener.focus(); } catch (e) {}
    window.close();
    return;
  }
  if (u) location.href = u; else history.back();
}

async function enregistrer(forcer) {
  etat("Enregistrement et mise à jour du site…");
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
    version = d.version; modifie = false; texteEnregistre = texte(); $("b-forcer").hidden = true; suivreSlide();
    etat("Enregistré à " + new Date().toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit", second: "2-digit" }), "ok");
    return true;
  } catch (e) {
    etat("Serveur injoignable (serveurHugoUX.py est-il lancé ?)", "erreur"); return false;
  }
}

async function demarrer() {
  $("nom-fichier").textContent = "content/" + CONFIG.fichier;
  if (CONFIG.onglet) {
    $("b-annuler").textContent = "Fermer"; $("b-annuler").title = "Fermer l'onglet (Q, ou Échap puis Q)";
    $("b-revenir").textContent = "Enregistrer et fermer";
    document.title = "✎ " + CONFIG.fichier.split("/").slice(-2, -1)[0];
  }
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
  texteEnregistre = contenu;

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
/* Quitter l'édition
   - Q (ou q) quand on n'est pas en train de taper dans le texte ;
   - dans le texte, Q s'écrit normalement : Échap sort du texte, puis Q quitte ;
   - bouton Annuler / Fermer.
   S'il y a eu une modification : « Voulez-vous enregistrer ? »
     Enregistrer (présélectionné, Entrée) → enregistre puis revient à la slide
     Annuler                               → revient sans enregistrer
     Échap                                 → referme la fenêtre, on reste dans l'éditeur */
const dlg = $("quitter");
function estModifie() { return modifie && texte() !== texteEnregistre; }
let sortiDuTexte = 0;                 // instant du dernier Échap dans le texte
function dansLeTexte() {
  if (Date.now() - sortiDuTexte < 400) return false;        // Échap vient d'être tapé : on est déjà « hors du texte »
  const a = document.activeElement;
  return !!a && (a.tagName === "TEXTAREA" || a.tagName === "INPUT" || a.isContentEditable || !!(a.closest && a.closest(".CodeMirror")));
}
function sortirDuTexte() {
  sortiDuTexte = Date.now();
  // le focus va sur l'en-tête (CodeMirror reprendrait sinon le focus aussitôt)
  const h = document.querySelector("header");
  h.tabIndex = -1;
  setTimeout(() => { if (cm) cm.getInputField().blur(); else $("source").blur(); h.focus({ preventScroll: true }); }, 0);
  const e = $("etat");
  e.className = "etat";
  e.innerHTML = (estModifie() ? "Modifications non enregistrées · " : "") + "<kbd>Q</kbd> pour quitter · clic dans le texte pour reprendre";
}
function quitter() {
  if (dlg.open) return;
  if (!estModifie()) { modifie = false; revenir(); return; }
  dlg.returnValue = "";
  dlg.showModal();
  dlg.querySelector("button.principal").focus();
}
dlg.addEventListener("close", async () => {
  if (dlg.returnValue === "enregistrer") { if (await enregistrer()) revenir(); }
  else if (dlg.returnValue === "annuler") { modifie = false; revenir(); }
  else if (cm) cm.focus();                                  // Échap : on reprend l'édition
});
dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(""); });   // clic à côté = Échap

$("b-annuler").onclick = quitter;
document.addEventListener("keydown", (e) => {
  if (dlg.open) return;                                     // la fenêtre gère Entrée / Échap elle-même
  const mod = e.ctrlKey || e.metaKey;
  const vueSpeciale = document.querySelector(".editor-preview-active, .editor-preview-active-side, .CodeMirror-fullscreen");
  if (mod && e.key.toLowerCase() === "s") { e.preventDefault(); enregistrer(); }
  else if (mod && e.key === "Enter") { e.preventDefault(); $("b-revenir").click(); }
  else if (e.key === "Escape" && !vueSpeciale) {
    e.preventDefault(); e.stopPropagation();
    if (dansLeTexte()) sortirDuTexte(); else quitter();     // Échap, Échap : quitte aussi
  }
  else if ((e.key === "q" || e.key === "Q") && !mod && !e.altKey && !e.isComposing && !dansLeTexte()) {
    e.preventDefault(); e.stopPropagation(); quitter();
  }
}, true);
window.addEventListener("beforeunload", (e) => { if (modifie) { e.preventDefault(); e.returnValue = ""; } });
demarrer();
</script>
</body>
</html>
"""


def demarrer_api(port_site):
    etat_session = EtatSession()
    origines = {f"http://localhost:{port_site}", f"http://127.0.0.1:{port_site}"}

    class APIEtat(BaseHTTPRequestHandler):
        def origine_autorisee(self):
            return self.headers.get("Origin") in origines

        def entetes(self, code, type_contenu="application/json; charset=utf-8"):
            self.send_response(code)
            self.send_header("Content-Type", type_contenu)
            self.send_header("Cache-Control", "no-store")
            origine = self.headers.get("Origin")
            if origine in origines:
                self.send_header("Access-Control-Allow-Origin", origine)
                self.send_header("Vary", "Origin")
            self.end_headers()

        def do_OPTIONS(self):
            if not self.origine_autorisee():
                self.entetes(403)
                return
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", self.headers["Origin"])
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Max-Age", "600")
            self.send_header("Vary", "Origin")
            self.end_headers()

        # ---------- éditeur ----------
        def hote_valide(self):
            # protège contre le « DNS rebinding » : seules les requêtes adressées à localhost passent
            return (self.headers.get("Host") or "").rsplit(":", 1)[0] in HOTES_LOCAUX

        def repondre(self, code, corps, type_contenu="application/json; charset=utf-8"):
            if not isinstance(corps, str):
                corps = json.dumps(corps, ensure_ascii=False)
            donnees = corps.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", type_contenu)
            self.send_header("Content-Length", str(len(donnees)))
            self.send_header("Cache-Control", "no-store")
            origine = self.headers.get("Origin")
            if origine in origines:
                self.send_header("Access-Control-Allow-Origin", origine)
                self.send_header("Vary", "Origin")
            self.end_headers()
            self.wfile.write(donnees)

        def get_editeur(self, url):
            q = dict(parse_qsl(url.query))
            if url.path == "/ping":
                return self.repondre(200, {"ok": True})
            if url.path == "/api/fichier":
                try:
                    p = fichier_md(q.get("fichier", ""))
                except ValueError as e:
                    return self.repondre(404, {"erreur": str(e)})
                return self.repondre(200, {"contenu": p.read_text("utf-8"), "version": version_md(p)})
            # /editer
            slide = q.get("slide", "0")
            retour = q.get("retour", "")
            config = {
                "fichier": q.get("fichier", ""),
                "slide": int(slide) if slide.isdigit() else 0,
                "retour": retour if url_locale(retour) else "",
                "ancre": q.get("ancre") == "1",
                "onglet": q.get("onglet") == "1",
            }
            page = PAGE.replace("__CONFIG__", json.dumps(config, ensure_ascii=False).replace("</", "<\\/"))
            return self.repondre(200, page, "text/html; charset=utf-8")

        def post_editeur(self):
            # en-tête personnalisé : un autre site ne peut pas l'envoyer (aucun CORS accordé pour lui)
            if self.headers.get("X-Editeur") != "1":
                return self.repondre(403, {"erreur": "requête refusée"})
            try:
                taille = int(self.headers.get("Content-Length", "0"))
                if taille < 1 or taille > 5_000_000:
                    raise ValueError("taille invalide")
                donnees = json.loads(self.rfile.read(taille).decode("utf-8"))
                p = fichier_md(donnees.get("fichier", ""))
                contenu = donnees["contenu"]
                if not isinstance(contenu, str):
                    raise ValueError("contenu invalide")
            except (ValueError, KeyError, json.JSONDecodeError) as e:
                return self.repondre(400, {"erreur": str(e)})
            if not donnees.get("forcer") and donnees.get("version") != version_md(p):
                return self.repondre(409, {"erreur": "Le fichier a été modifié ailleurs depuis son ouverture."})
            with RELANCES_COND:
                n_avant = RELANCES["n"]
            sauvegarder_md(p)
            ecrire_md(p, contenu)
            print(time.strftime("%H:%M:%S"), "✎ enregistré :", os.path.relpath(p, RACINE))
            pret = attendre_hugo(port_site, n_avant)
            return self.repondre(200, {"ok": True, "version": version_md(p), "hugo": pret})

        # ---------- routes ----------
        def do_GET(self):
            url = urlsplit(self.path)
            if url.path in ("/ping", "/api/fichier", "/editer"):
                if not self.hote_valide():
                    return self.repondre(403, {"erreur": "hôte refusé"})
                return self.get_editeur(url)
            if self.path != "/etat-session" or not self.origine_autorisee():
                self.entetes(403 if self.path == "/etat-session" else 404)
                return
            contenu = json.dumps(etat_session.lire(), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(contenu)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Access-Control-Allow-Origin", self.headers["Origin"])
            self.send_header("Vary", "Origin")
            self.end_headers()
            self.wfile.write(contenu)

        def do_POST(self):
            if urlsplit(self.path).path == "/api/fichier":
                if not self.hote_valide():
                    return self.repondre(403, {"erreur": "hôte refusé"})
                return self.post_editeur()
            if self.path != "/etat-session" or not self.origine_autorisee():
                self.entetes(403 if self.path == "/etat-session" else 404)
                return
            try:
                if self.headers.get_content_type() != "application/json":
                    raise ValueError
                taille = int(self.headers.get("Content-Length", "0"))
                if taille < 1 or taille > 16_384:
                    raise ValueError
                charge = json.loads(self.rfile.read(taille))
            except (ValueError, json.JSONDecodeError):
                self.entetes(400)
                return
            self.entetes(204 if etat_session.modifier(charge) else 400)

        def log_message(self, format, *args):
            pass

    serveur = ThreadingHTTPServer(("127.0.0.1", port_site + 1), APIEtat)
    thread = threading.Thread(target=serveur.serve_forever, name="etat-session", daemon=True)
    thread.start()
    return serveur


def etat():
    """Empreinte légère de tous les fichiers surveillés (date de modification + taille)."""
    vu = {}
    for nom in SURVEILLES:
        base = RACINE / nom
        if base.is_file():
            st = base.stat(); vu[str(base)] = (st.st_mtime_ns, st.st_size); continue
        if not base.is_dir():
            continue
        for dossier, _, fichiers in os.walk(base):
            for f in fichiers:
                if f in IGNORES or f.startswith(".~") or f.endswith((".swp", ".tmp")):
                    continue
                chemin = os.path.join(dossier, f)
                try:
                    st = os.stat(chemin); vu[chemin] = (st.st_mtime_ns, st.st_size)
                except FileNotFoundError:
                    pass
    return vu


def port_occupe(p):
    """Vrai si un serveur écoute déjà sur ce port, ou s'il ne peut pas être réservé."""
    # 1) Quelqu'un répond-il déjà ? (IPv4, et IPv6 : sur Mac, « localhost » passe souvent par ::1)
    for famille, hote in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        try:
            with socket.socket(famille, socket.SOCK_STREAM) as s:
                s.settimeout(0.3)
                if s.connect_ex((hote, p)) == 0:
                    return True
        except OSError:
            pass                                         # IPv6 indisponible : rien à vérifier
    # 2) Peut-on le réserver ? (SO_REUSEADDR, comme Hugo et le serveur Python :
    #    un port tout juste libéré, en TIME_WAIT après un arrêt, reste utilisable)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", p))
        except OSError:
            return True
    return False


def port_libre(port):
    """Vrai si le port du site ET le port + 1 (éditeur / API) sont libres."""
    return not port_occupe(port) and not port_occupe(port + 1)


def trouver_port(depart, pas=10, essais=50):
    """Premier port libre parmi depart, depart + pas, depart + 2×pas…"""
    for i in range(essais):
        port = depart + i * pas
        if port > 65534:
            break
        if port_libre(port):
            return port
    return None


def demarrer(port):
    cmd = ["hugo", "server", "--port", str(port), "--bind", "127.0.0.1",
           "--disableFastRender", "--ignoreCache", "--noHTTPCache", "--watch=false"]
    return subprocess.Popen(cmd, cwd=RACINE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)


def arreter(proc):
    if proc and proc.poll() is None:
        proc.send_signal(signal.SIGINT)
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def main():
    ap = argparse.ArgumentParser(description="hugo server avec relance automatique à chaque modification")
    ap.add_argument("--port", type=int, default=1313)
    ap.add_argument("--pas", type=int, default=10, help="écart entre deux ports essayés si le port est occupé (défaut 10)")
    ap.add_argument("--intervalle", type=float, default=0.7, help="secondes entre deux vérifications")
    a = ap.parse_args()
    if not 1 <= a.port <= 65534:
        ap.error("--port doit être compris entre 1 et 65534")
    if a.pas < 2:
        ap.error("--pas doit valoir au moins 2 (le port + 1 est réservé à l'éditeur)")

    demande = a.port
    a.port = trouver_port(demande, a.pas)
    if a.port is None:
        print(f"Aucun port libre trouvé à partir de {demande} (de {a.pas} en {a.pas}).", file=sys.stderr)
        return 1
    if a.port != demande:
        print(f"Port {demande} déjà utilisé → port {a.port}.")

    print(f"Projet : {RACINE}")
    print(f"Ouvrez http://localhost:{a.port}/  —  Ctrl+C pour arrêter.")
    print("Édition : crayon ✎ dans la boîte à outils (coin haut-droit).\n")
    try:
        api = demarrer_api(a.port)
    except OSError as e:
        print(f"Impossible de démarrer l’API d’état sur le port {a.port + 1} : {e}", file=sys.stderr)
        return 1
    proc = None
    try:
        proc = demarrer(a.port)
        avant = etat()
        while True:
            time.sleep(a.intervalle)
            if proc.poll() is not None:            # Hugo s'est arrêté (erreur de modèle, port occupé…)
                err = proc.stderr.read() if proc.stderr else ""
                print("Hugo s'est arrêté :\n" + err.strip()[-1500:])
                print("Corrigez puis enregistrez un fichier : relance automatique.")
                while etat() == avant:
                    time.sleep(a.intervalle)
                avant = etat(); proc = demarrer(a.port); signaler_relance(); continue
            maintenant = etat()
            if maintenant != avant:
                time.sleep(0.3)                      # laisser l'éditeur finir d'écrire
                maintenant = etat()
                modifies = [p for p in set(avant) | set(maintenant) if avant.get(p) != maintenant.get(p)]
                noms = ", ".join(os.path.relpath(p, RACINE) for p in modifies[:3])
                print(time.strftime("%H:%M:%S"), "modifié :", noms + (" …" if len(modifies) > 3 else ""), "→ relance de Hugo")
                arreter(proc); proc = demarrer(a.port); avant = maintenant; signaler_relance()
    except KeyboardInterrupt:
        print("\nArrêt.")
    finally:
        arreter(proc)
        api.shutdown()
        api.server_close()


if __name__ == "__main__":
    sys.exit(main() or 0)
