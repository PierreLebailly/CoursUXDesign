#!/usr/bin/env python3
"""Reconstruit des slides PowerPoint en « scènes » Hugo : fond d'origine + objets indépendants.

Usage : ppt2scene.py deck.pptx sortie/ 3 6 7 9 15        (numéros = slides visibles, comme dans index.md)

Pour chaque slide :
  - images/NN-fond.jpg     : le fond de la slide (fond PowerPoint, éléments du masque, photo plein cadre du dessous)
  - images/NN-objet-k.png  : chaque image / dessin posé dessus, rendu seul (recadrage, rotation, effets compris)
  - le texte de chaque forme devient une zone de texte {{< objet >}} (position, taille, couleur, gras…)
Écrit sortie/scenes.json : { "NN": { "ligne": "<!-- : scene=… -->", "objets": [...lignes markdown...], "alertes": [...] } }
"""
import sys, os, re, io, copy, json, subprocess, shutil, tempfile, colorsys
from collections import Counter
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from lxml import etree
from PIL import Image
import numpy as np

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
MC = 'http://schemas.openxmlformats.org/markup-compatibility/2006'
SHAPE_TAGS = {qn('p:sp'), qn('p:pic'), qn('p:grpSp'), qn('p:cxnSp'), qn('p:graphicFrame'), '{%s}AlternateContent' % MC, qn('p:contentPart')}
DPI = 192
SANS_ANIM = set()
EMU_IN = 914400


def loc(el): return etree.QName(el).localname


def kids(el):
    return [c for c in el if c.tag in SHAPE_TAGS]


# ------------------------------------------------------------------ couleurs
class Couleurs:
    def __init__(self, master):
        self.theme = {}
        th = None
        for rel in master.part.rels.values():
            if rel.reltype == RT.THEME: th = etree.fromstring(rel.target_part.blob)
        self.fonts = {'+mn-lt': 'Calibri', '+mj-lt': 'Calibri Light'}
        self.txdef = None; self.spdef = None
        if th is not None:
            cs = th.find('.//{%s}clrScheme' % A)
            for c in cs:
                v = c[0]
                self.theme[loc(c)] = v.get('lastClr') if loc(v) == 'sysClr' else v.get('val')
            mj = th.find('.//{%s}majorFont/{%s}latin' % (A, A)); mn = th.find('.//{%s}minorFont/{%s}latin' % (A, A))
            if mj is not None: self.fonts['+mj-lt'] = mj.get('typeface')
            if mn is not None: self.fonts['+mn-lt'] = mn.get('typeface')
            self.txdef = th.find('.//{%s}objectDefaults/{%s}txDef' % (A, A))
            self.spdef = th.find('.//{%s}objectDefaults/{%s}spDef' % (A, A))
        cm = master._element.find(qn('p:clrMap'))
        self.map = dict(cm.attrib) if cm is not None else {}

    def font(self, face):
        if not face: return None
        return self.fonts.get(face, face)

    def lire(self, el):
        """el : élément contenant un srgbClr/schemeClr/… -> (r,g,b,alpha) ou None"""
        if el is None: return None
        c = None
        for x in el:
            if loc(x) in ('srgbClr', 'schemeClr', 'sysClr', 'prstClr', 'scrgbClr'): c = x; break
        if c is None: return None
        n = loc(c)
        if n == 'srgbClr': hexa = c.get('val')
        elif n == 'sysClr': hexa = c.get('lastClr') or '000000'
        elif n == 'schemeClr':
            v = c.get('val'); v = self.map.get(v, v)
            hexa = self.theme.get(v, '000000')
        elif n == 'prstClr':
            hexa = {'black': '000000', 'white': 'FFFFFF', 'red': 'FF0000', 'blue': '0000FF', 'green': '008000', 'yellow': 'FFFF00'}.get(c.get('val'), '000000')
        else:
            return (0, 0, 0, 1)
        r, g, b = int(hexa[0:2], 16), int(hexa[2:4], 16), int(hexa[4:6], 16)
        alpha = 1.0
        for m in c:
            t = loc(m); v = int(m.get('val', '100000')) / 100000
            if t in ('lumMod', 'lumOff'):
                h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
                l = l * v if t == 'lumMod' else l + v
                l = max(0, min(1, l)); rr, gg, bb = colorsys.hls_to_rgb(h, l, s)
                r, g, b = round(rr * 255), round(gg * 255), round(bb * 255)
            elif t == 'tint':
                r, g, b = [round(x + (255 - x) * (1 - v)) for x in (r, g, b)]
            elif t == 'shade':
                r, g, b = [round(x * v) for x in (r, g, b)]
            elif t == 'alpha':
                alpha = v
        return (r, g, b, alpha)


def css_couleur(c):
    if c is None: return None
    r, g, b, a = c
    if a >= 0.999: return '#%02X%02X%02X' % (r, g, b)
    return 'rgba(%d,%d,%d,%.2f)' % (r, g, b, a)


# ------------------------------------------------------------------ styles de texte (héritage)
def lvl_style(lst, lvl):
    if lst is None: return None
    return lst.find('{%s}lvl%dpPr' % (A, lvl + 1))


def ph_info(sp):
    ph = sp.find('.//' + qn('p:nvPr') + '/' + qn('p:ph'))
    if ph is None: return None
    return (ph.get('type') or 'body', ph.get('idx'))


def trouver_ph(conteneur, typ, idx):
    cand = []
    for sp in conteneur.iter(qn('p:sp')):
        inf = ph_info(sp)
        if inf: cand.append((inf, sp))
    if idx is not None:
        for (t, i), sp in cand:
            if i == idx: return sp
    norm = {'ctrTitle': 'title', 'subTitle': 'body', 'obj': 'body'}
    for (t, i), sp in cand:
        if t == typ: return sp
    for (t, i), sp in cand:
        if norm.get(t, t) == norm.get(typ, typ): return sp
    return None


class Styles:
    def __init__(self, prs, slide):
        self.slide = slide
        self.layout = slide.slide_layout
        self.master = self.layout.slide_master
        self.coul = Couleurs(self.master)
        txs = self.master._element.find(qn('p:txStyles'))
        self.title = txs.find(qn('p:titleStyle')) if txs is not None else None
        self.body = txs.find(qn('p:bodyStyle')) if txs is not None else None
        self.other = txs.find(qn('p:otherStyle')) if txs is not None else None
        self.defaut = prs.part._element.find(qn('p:defaultTextStyle'))

    def chaine(self, sp):
        """listes de styles (lstStyle) de la plus précise à la plus générale + bodyPr hérités"""
        lst = [sp.find(qn('p:txBody') + '/' + qn('a:lstStyle'))]
        bodies = [sp.find(qn('p:txBody') + '/' + qn('a:bodyPr'))]
        inf = ph_info(sp)
        if inf:
            typ, idx = inf
            for cont in (self.layout._element, self.master._element):
                p = trouver_ph(cont, typ, idx)
                if p is not None:
                    lst.append(p.find(qn('p:txBody') + '/' + qn('a:lstStyle')))
                    bodies.append(p.find(qn('p:txBody') + '/' + qn('a:bodyPr')))
            if typ in ('title', 'ctrTitle'): lst.append(self.title)
            elif typ in ('body', 'subTitle', 'obj'): lst.append(self.body)
            else: lst.append(self.other)
        else:
            d = self.coul.txdef if sp.find('.//' + qn('p:cNvSpPr')) is not None and sp.find('.//' + qn('p:cNvSpPr')).get('txBox') == '1' else self.coul.spdef
            if d is not None:
                lst.append(d.find('{%s}lstStyle' % A)); bodies.append(d.find('{%s}bodyPr' % A))
        lst.append(self.defaut)
        return [x for x in lst if x is not None], [b for b in bodies if b is not None]


# ------------------------------------------------------------------ géométrie
def xfrm_of(el):
    n = loc(el)
    if n == 'grpSp': return el.find(qn('p:grpSpPr') + '/' + qn('a:xfrm'))
    if n == 'graphicFrame': return el.find(qn('p:xfrm'))
    for x in el.iter('{%s}xfrm' % A): return x
    return None


def boite(xf):
    off = xf.find('{%s}off' % A); ext = xf.find('{%s}ext' % A)
    return [int(off.get('x')), int(off.get('y')), int(ext.get('cx')), int(ext.get('cy'))]


def transforme(chaine_groupes, b):
    """applique les transformations des groupes (du plus profond au plus haut)"""
    x, y, w, h = b
    for g in reversed(chaine_groupes):
        xf = xfrm_of(g)
        if xf is None: continue
        ox, oy, ew, eh = boite(xf)
        co = xf.find('{%s}chOff' % A); ce = xf.find('{%s}chExt' % A)
        cx, cy = int(co.get('x')), int(co.get('y')); cw, chh = int(ce.get('cx')), int(ce.get('cy'))
        sx = ew / cw if cw else 1; sy = eh / chh if chh else 1
        x, y, w, h = ox + (x - cx) * sx, oy + (y - cy) * sy, w * sx, h * sy
    return x, y, w, h


# ------------------------------------------------------------------ texte -> markdown
def echapper(t):
    t = t.replace('\\', '\\\\').replace('*', '\\*').replace('_', '\\_').replace('`', '\\`')
    t = t.replace('[', '\\[').replace('<', '&lt;').replace('{{', '{ {')
    return t


def debut_ligne(t):
    t = t.lstrip()
    t = re.sub(r'^([#>+\-=|])', r'\\\1', t)
    t = re.sub(r'^(\d+)([.)])', r'\1\\\2', t)
    return t


WINGDINGS = {0x80: '⓪', 0x81: '①', 0x82: '②', 0x83: '③', 0x84: '④', 0x85: '⑤', 0x86: '⑥', 0x87: '⑦', 0x88: '⑧', 0x89: '⑨', 0x8A: '⑩',
             0x8B: '⓿', 0x8C: '❶', 0x8D: '❷', 0x8E: '❸', 0x8F: '❹', 0x90: '❺', 0x91: '❻', 0x92: '❼', 0x93: '❽', 0x94: '❾', 0x95: '❿',
             0x9F: '•', 0xA7: '▪', 0x6C: '●', 0x6D: '❍', 0x6E: '■', 0x6F: '□', 0x71: '❑', 0x75: '◆', 0x76: '❖', 0xA8: '◻', 0xD8: '➢',
             0xE0: '➔', 0xE8: '➔', 0xF0: '⇨', 0xFB: '✗', 0xFC: '✓', 0xFD: '☒', 0xFE: '☑', 0x4A: '☺', 0x4C: '☹', 0x46: '☞', 0x21: '✏',
             0x3F: '✍', 0xAB: '★', 0x77: '⬥', 0xF8: '➘'}
SYMBOL = {0xB7: '•', 0xAE: '→', 0xAC: '←', 0xAD: '↑', 0xAF: '↓', 0xD7: '×', 0xB4: '×', 0xB3: '≥', 0xA3: '≤', 0xB9: '≠', 0xA5: '∞', 0xB0: '°', 0xB1: '±',
          0x61: 'α', 0x62: 'β', 0x67: 'γ', 0x64: 'δ', 0x6C: 'λ', 0x6D: 'μ', 0x70: 'π', 0x73: 'σ', 0x53: 'Σ', 0x44: 'Δ', 0x57: 'Ω', 0xDE: '⇒', 0xDB: '⇔'}


def symbole(t, face):
    if not face: return t
    f = face.lower()
    table = WINGDINGS if 'wingdings' in f or 'webdings' in f else SYMBOL if f == 'symbol' else None
    if table is None: return t
    out = []
    for ch in t:
        c = ord(ch)
        if 0xF000 <= c <= 0xF0FF: c -= 0xF000
        out.append(table.get(c, '•' if table is WINGDINGS else ch))
    return ''.join(out)


def fmt_pt(v):
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    return s


class Texte:
    def __init__(self, styles):
        self.st = styles; self.c = styles.coul

    def prop(self, chaine, lvl, nom):
        """attribut de pPr de niveau lvl (algn…)"""
        for lst in chaine:
            l = lvl_style(lst, lvl)
            if l is not None and l.get(nom) is not None: return l.get(nom)
        return None

    def defrpr(self, chaine, lvl):
        out = []
        for lst in chaine:
            l = lvl_style(lst, lvl)
            if l is not None:
                d = l.find('{%s}defRPr' % A)
                if d is not None: out.append(d)
        return out

    def puce(self, ppr, chaine, lvl):
        srcs = ([ppr] if ppr is not None else []) + [lvl_style(lst, lvl) for lst in chaine]
        for s in srcs:
            if s is None: continue
            if s.find('{%s}buNone' % A) is not None: return None
            b = s.find('{%s}buChar' % A)
            if b is not None:
                bf = s.find('{%s}buFont' % A)
                return symbole(b.get('char'), bf.get('typeface') if bf is not None else None)
            if s.find('{%s}buAutoNum' % A) is not None: return '#'
        return None

    def interligne(self, ppr, chaine, lvl):
        srcs = ([ppr] if ppr is not None else []) + [lvl_style(lst, lvl) for lst in chaine]
        for s in srcs:
            if s is None: continue
            ls = s.find('{%s}lnSpc/{%s}spcPct' % (A, A))
            if ls is not None: return int(ls.get('val')) / 100000
        return 1.0

    def extraire(self, sp):
        tb = sp.find(qn('p:txBody'))
        if tb is None: return None
        chaine, bodies = self.st.chaine(sp)
        bp = {}
        for b in reversed(bodies): bp.update(b.attrib)
        auto = None; reduc = 0
        for b in bodies:
            na = b.find('{%s}normAutofit' % A)
            if na is not None:
                auto = int(na.get('fontScale', '100000')) / 100000; reduc = int(na.get('lnSpcReduction', '0')) / 100000; break
            if b.find('{%s}noAutofit' % A) is not None or b.find('{%s}spAutoFit' % A) is not None: break
        echelle = auto or 1.0
        # couleur de texte par défaut d'une forme (style de la forme)
        fr = sp.find(qn('p:style') + '/' + qn('a:fontRef'))
        coul_forme = self.c.lire(fr) if fr is not None else None
        paras = []
        for p in tb.findall('{%s}p' % A):
            ppr = p.find('{%s}pPr' % A)
            lvl = int(ppr.get('lvl', '0')) if ppr is not None else 0
            algn = (ppr.get('algn') if ppr is not None and ppr.get('algn') else None) or self.prop(chaine, lvl, 'algn') or 'l'
            defs = self.defrpr(chaine, lvl)
            runs = []
            for r in p:
                n = loc(r)
                if n == 'br': runs.append({'t': '\n'}); continue
                if n not in ('r', 'fld'): continue
                t = ''.join(x.text or '' for x in r.findall('{%s}t' % A))
                if not t: continue
                rpr = r.find('{%s}rPr' % A)
                srcs = ([rpr] if rpr is not None else []) + ([ppr.find('{%s}defRPr' % A)] if ppr is not None and ppr.find('{%s}defRPr' % A) is not None else []) + defs

                def att(nom, defaut=None):
                    for s in srcs:
                        if s.get(nom) is not None: return s.get(nom)
                    return defaut

                def sous(tag):
                    for s in srcs:
                        e = s.find('{%s}%s' % (A, tag))
                        if e is not None: return e
                    return None
                sz = int(att('sz', '1800')) / 100 * echelle
                coul = None
                for s in srcs:
                    sf = s.find('{%s}solidFill' % A)
                    if sf is not None: coul = self.c.lire(sf); break
                    if s.find('{%s}noFill' % A) is not None: coul = (0, 0, 0, 0); break
                if coul is None: coul = coul_forme
                if coul is None: coul = self.c.lire(etree.fromstring('<a:x xmlns:a="%s"><a:schemeClr val="tx1"/></a:x>' % A))
                lat = sous('latin')
                face = self.c.font(lat.get('typeface')) if lat is not None else None
                sym = rpr.find('{%s}sym' % A) if rpr is not None else None
                if sym is not None: t = symbole(t, sym.get('typeface'))
                elif face: t = symbole(t, face)
                lien = None
                hl = rpr.find('{%s}hlinkClick' % A) if rpr is not None else None
                if hl is not None and hl.get('{%s}id' % R):
                    try: lien = self.st.slide.part.rels[hl.get('{%s}id' % R)].target_ref
                    except Exception: lien = None
                cap = att('cap')
                if cap == 'all': t = t.upper()
                runs.append({'t': t, 'sz': round(sz * 2) / 2, 'b': att('b') in ('1', 'true'), 'i': att('i') in ('1', 'true'),
                             'u': att('u', 'none') != 'none', 's': att('strike', 'noStrike') != 'noStrike',
                             'c': css_couleur(coul), 'f': face, 'lien': lien})
            puce = self.puce(ppr, chaine, lvl) if any(r.get('t', '').strip() for r in runs) else None
            epr = p.find('{%s}endParaRPr' % A)
            vsz = None
            if epr is not None and epr.get('sz'): vsz = int(epr.get('sz')) / 100 * echelle
            else:
                for d in defs:
                    if d.get('sz'): vsz = int(d.get('sz')) / 100 * echelle; break
            ind = int((ppr.get('indent') if ppr is not None and ppr.get('indent') else None) or self.prop(chaine, lvl, 'indent') or 0)
            paras.append({'runs': runs, 'algn': algn, 'puce': puce, 'lvl': lvl, 'vsz': vsz or 18 * echelle, 'indent': ind,
                          'ls': self.interligne(ppr, chaine, lvl), 'marL': int((ppr.get('marL') if ppr is not None and ppr.get('marL') else None) or self.prop(chaine, lvl, 'marL') or 0)})
        if not any(r.get('t', '').strip() for pa in paras for r in pa['runs']): return None
        return {'paras': paras, 'body': bp, 'reduc': reduc, 'auto': auto is not None}

    def markdown(self, info):
        tous = [r for pa in info['paras'] for r in pa['runs'] if r.get('t', '').strip() and r['t'] != '\n']
        polices = Counter()
        for r in tous: polices[r['f']] += len(r['t'])
        police = polices.most_common(1)[0][0]
        for pa in info['paras']:            # les écarts de police d'un mot à l'autre sont ignorés
            for r in pa['runs']:
                if r['t'] != '\n': r['f'] = police

        def mode(rs):
            c = Counter()
            for r in rs: c[(r['sz'], r['c'], r['i'])] += len(r['t'])
            return c.most_common(1)[0][0]
        grasses = [r for r in tous if r['b']]; normales = [r for r in tous if not r['b']]
        fort = None
        if normales:
            sz, c, i = mode(normales); base = {'sz': sz, 'c': c, 'b': False, 'i': i, 'f': police}
            if grasses: fort = dict(zip(('sz', 'c', 'i'), mode(grasses)))
        else:
            sz, c, i = mode(grasses); base = {'sz': sz, 'c': c, 'b': True, 'i': i, 'f': police}
        self.fort = fort
        W = self.W
        lignes = []          # (texte, bloc)
        num = 0
        retrait = any(pa['marL'] or pa['indent'] for pa in info['paras'] if pa['runs'])
        for pa in info['paras']:
            # fusion des runs de même style
            m = []
            for r in pa['runs']:
                if r['t'] == '\n': m.append(r); continue
                if m and m[-1]['t'] != '\n' and all(m[-1].get(k) == r.get(k) for k in ('sz', 'b', 'i', 'u', 's', 'c', 'f', 'lien')):
                    m[-1] = dict(m[-1], t=m[-1]['t'] + r['t'])
                else: m.append(dict(r))
            # un saut de ligne en fin de paragraphe crée une ligne vide dans PowerPoint : on la garde
            sous_lignes = [[]]
            for r in m:
                if r['t'] == '\n': sous_lignes.append([]); continue
                sous_lignes[-1].append(r)
            for k, sl in enumerate(sous_lignes):
                morceaux = []
                for r in sl:
                    t = r['t']; g = len(t) - len(t.lstrip()); d = len(t) - len(t.rstrip())
                    coeur = echapper(t.strip())
                    if not coeur: morceaux.append(t); continue
                    css = []
                    estfort = fort and r['b'] and not base['b'] and r['sz'] == fort['sz'] and r['c'] == fort['c']
                    if estfort: r = dict(r, sz=base['sz'], c=base['c'], b=False)
                    if r['sz'] != base['sz']: css.append('font-size:%sem' % fmt_pt(r['sz'] / base['sz']))
                    if r['c'] != base['c']: css.append('color:%s' % r['c'])
                    deco = [x for x, ok in (('underline', r['u']), ('line-through', r['s'])) if ok]
                    if deco: css.append('text-decoration:%s' % ' '.join(deco))
                    if r['b'] != base['b']: css.append('font-weight:%s' % ('700' if r['b'] else '400'))
                    if r['i'] != base['i']:
                        if not css and r['i']: coeur = '*%s*' % coeur if re.match(r'^\w.*\w$|^\w$', t.strip()) else '<em>%s</em>' % coeur
                        else: css.append('font-style:%s' % ('italic' if r['i'] else 'normal'))
                    if css: coeur = '<span style="%s">%s</span>' % (';'.join(css), coeur)
                    if estfort:
                        coeur = '**%s**' % coeur if re.match(r'^\w.*\w$|^\w$', t.strip()) else '<strong>%s</strong>' % coeur
                    if r['lien']: coeur = '[%s](%s)' % (coeur, r['lien'])
                    morceaux.append(' ' * g + coeur + ' ' * d)
                brut = ''.join(morceaux)
                tete = brut[:len(brut) - len(brut.lstrip())].replace('\t', '    ')
                ligne = brut.strip()
                if ligne and tete: ligne = '&nbsp;' * len(tete) + ligne
                if k == 0 and pa['puce'] and ligne:
                    if pa['puce'] == '#': num += 1; ligne = '%d.&nbsp;' % num + ligne
                    else: ligne = echapper(pa['puce']) + '&nbsp;' + ligne
                if not ligne:
                    ligne = '&nbsp;' if abs(pa['vsz'] - base['sz']) < 0.5 else '<span style="font-size:%sem">&nbsp;</span>' % fmt_pt(pa['vsz'] / base['sz'])
                else:
                    ligne = debut_ligne(ligne)
                if retrait:
                    ml = pa['marL'] / W * 100; ti = pa['indent'] / W * 100 if k == 0 else 0
                    st = 'display:block'
                    if ml: st += ';padding-left:calc(%.2f * var(--su, 1cqw))' % ml
                    if ti: st += ';text-indent:calc(%.2f * var(--su, 1cqw))' % ti
                    ligne = '<span style="%s">%s</span>' % (st, ligne)
                lignes.append(ligne)
        while lignes and lignes[-1].endswith('&nbsp;') and len(lignes) > 1 and lignes[-1] in ('&nbsp;',): lignes.pop()
        texte = ('\n' if retrait else ' \\\n').join(lignes)
        algns = [pa['algn'] for pa in info['paras'] if any(r.get('t', '').strip() for r in pa['runs'])]
        lss = [pa['ls'] for pa in info['paras'] if any(r.get('t', '').strip() for r in pa['runs'])]
        return base, texte, Counter(algns).most_common(1)[0][0], Counter(lss).most_common(1)[0][0]


# ------------------------------------------------------------------ animations PowerPoint
def effet_ppt(pid, sub):
    if pid == '1': return 'apparition'
    if pid == '2': return {'4': 'vol-bas', '8': 'vol-gauche', '2': 'vol-droite', '1': 'vol-haut'}.get(sub, 'vol-bas')
    if pid in ('53', '21', '23', '31'): return 'zoom'
    return 'fondu'


def animations(slide):
    """spid -> {'ap': clic d'apparition, 'dis': clic de disparition, 'effet', 'acc': [clics d'accent], 'ch': [(clic, dx, dy)]}"""
    res = {}
    tm = slide._element.find(qn('p:timing'))
    if tm is None: return res
    main = next((c for c in tm.iter(qn('p:cTn')) if c.get('nodeType') == 'mainSeq'), None)
    if main is None or main.find(qn('p:childTnLst')) is None: return res
    k = 0
    for grp in main.find(qn('p:childTnLst')).findall(qn('p:par')):
        effs = [c for c in grp.iter(qn('p:cTn')) if c.get('presetClass')]
        if not effs: continue
        cond = grp.find(qn('p:cTn') + '/' + qn('p:stCondLst') + '/' + qn('p:cond'))
        if (cond is not None and cond.get('delay') == 'indefinite') or any(c.get('nodeType') == 'clickEffect' for c in effs):
            k += 1
        for c in effs:
            cls = c.get('presetClass')
            for spid in {t.get('spid') for t in c.iter(qn('p:spTgt'))}:
                d = res.setdefault(spid, {})
                if cls == 'entr':
                    d.setdefault('ap', k); d.setdefault('effet', effet_ppt(c.get('presetID'), c.get('presetSubtype')))
                elif cls == 'exit':
                    d.setdefault('dis', k); d.setdefault('effet', effet_ppt(c.get('presetID'), c.get('presetSubtype')))
                elif cls == 'emph':
                    d.setdefault('acc', []).append(k)
                elif cls == 'path':
                    m = c.find('.//' + qn('p:animMotion'))
                    nums = re.findall(r'-?\d*\.?\d+(?:[eE]-?\d+)?', m.get('path', '')) if m is not None else []
                    if len(nums) >= 2: d.setdefault('ch', []).append((k, float(nums[-2]), float(nums[-1])))
    return res


def attrs_anim(an):
    if not an: return ''
    out = []
    if 'ap' in an: out.append('apparait="%d"' % an['ap'])
    if 'dis' in an: out.append('disparait="%d"' % an['dis'])
    if an.get('effet') and ('ap' in an or 'dis' in an) and an['effet'] != 'fondu': out.append('effet="%s"' % an['effet'])
    if an.get('acc'): out.append('accent="%s"' % ' '.join(str(x) for x in an['acc']))
    if an.get('ch'): out.append('chemin="%s"' % ';'.join('%d:%.4f:%.4f' % c for c in an['ch']))
    return (' ' + ' '.join(out)) if out else ''


# ------------------------------------------------------------------ duplication de slides
def arbre(slide):
    return slide._element.find(qn('p:cSld')).find(qn('p:spTree'))


def dupliquer(prs, src):
    new = prs.slides.add_slide(src.slide_layout)
    c = copy.deepcopy(src._element.find(qn('p:cSld')))
    new._element.replace(new._element.find(qn('p:cSld')), c)
    for k, v in src._element.attrib.items(): new._element.set(k, v)
    mapping = {}
    for rid, rel in src.part.rels.items():
        if rel.reltype in (RT.SLIDE_LAYOUT, RT.NOTES_SLIDE): continue
        if rel.is_external: mapping[rid] = new.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        else: mapping[rid] = new.part.relate_to(rel.target_part, rel.reltype)
    for el in c.iter():
        for att in list(el.attrib):
            if att.startswith('{%s}' % R) and el.get(att) in mapping: el.set(att, mapping[el.get(att)])
    return new


def fond_transparent(slide, couleur):
    csld = slide._element.find(qn('p:cSld'))
    old = csld.find(qn('p:bg'))
    if old is not None: csld.remove(old)
    bg = etree.fromstring('<p:bg xmlns:p="%s" xmlns:a="%s"><p:bgPr><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>' % (P, A, couleur))
    csld.insert(0, bg)
    slide._element.set('showMasterSp', '0')


def feuilles(sptree, chemin=(), groupes=()):
    out = []
    for i, c in enumerate(kids(sptree)):
        if c.tag == qn('p:grpSp'): out += feuilles(c, chemin + (i,), groupes + (c,))
        else: out.append((chemin + (i,), c, groupes))
    return out


def garder_chemin(sptree, chemin):
    el = sptree
    for i in chemin:
        ks = kids(el)
        for j, k in enumerate(ks):
            if j != i: el.remove(k)
        el = ks[i]
    return el


def vider_texte(el):
    for p in el.iter('{%s}p' % A):
        for r in list(p):
            if loc(r) in ('r', 'br', 'fld'): p.remove(r)


def md2html(md):
    h = md
    h = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', h)
    h = re.sub(r'(?<![\\*])\*(?!\*)(.+?)(?<!\\)\*', r'<em>\1</em>', h)
    h = h.replace(' \\\n', '<br>').replace('\n', ' ')
    h = re.sub(r'\[(.+?)\]\((\S+?)\)', r'<a href="\2">\1</a>', h)
    h = re.sub(r'\\([\\*_`\[#>+\-=|.)])', r'\1', h)
    return h


def bordure(tcpr, cote, coul, W):
    if tcpr is None: return None
    ln = tcpr.find('{%s}ln%s' % (A, cote))
    if ln is None or ln.find('{%s}noFill' % A) is not None: return None
    c = coul.lire(ln.find('{%s}solidFill' % A)) if ln.find('{%s}solidFill' % A) is not None else None
    if c is None: return None
    w = int(ln.get('w', '12700')) / W * 100
    return 'calc(%.3f * var(--su, 1cqw)) solid %s' % (max(w, 0.05), css_couleur(c))


def tableau_html(tx, t, W, H):
    x, y, w, h = t['boite']; cols = t['cols']; tot = sum(cols)
    lignes_html = {}
    for c in t['cells']:
        st = []; tcpr = c['tcpr']; bp = c['bpr']
        pad = [int(bp.get(k)) / W * 100 for k in ('tIns', 'rIns', 'bIns', 'lIns')]
        st.append('padding:%s' % ' '.join('calc(%.2f * var(--su, 1cqw))' % v for v in pad))
        st.append('vertical-align:%s' % {'ctr': 'middle', 'b': 'bottom'}.get(bp.get('anchor'), 'top'))
        if tcpr is not None and tcpr.find('{%s}solidFill' % A) is not None:
            st.append('background:%s' % css_couleur(tx.c.lire(tcpr.find('{%s}solidFill' % A))))
        for cote, prop in (('L', 'left'), ('R', 'right'), ('T', 'top'), ('B', 'bottom')):
            b = bordure(tcpr, cote, tx.c, W)
            if b: st.append('border-%s:%s' % (prop, b))
        contenu = ''
        if c['info']:
            base, md, algn, ls = tx.markdown(c['info'])
            st.append('font-size:calc(%s * var(--su, 1cqw) / 9.6)' % fmt_pt(base['sz']))
            if base['c']: st.append('color:%s' % base['c'])
            if base['b']: st.append('font-weight:700')
            if base['i']: st.append('font-style:italic')
            a = {'ctr': 'center', 'r': 'right', 'just': 'justify'}.get(algn)
            if a: st.append('text-align:%s' % a)
            st.append('line-height:%s' % fmt_pt(1.2 * ls))
            if tx.fort:
                st.append('--objet-gras:calc(%s * var(--su, 1cqw) / 9.6)' % fmt_pt(tx.fort['sz']))
                st.append('--objet-gras-couleur:%s' % tx.fort['c'])
            contenu = md2html(md)
        attrs = ''
        if c['gs'] > 1: attrs += ' colspan="%d"' % c['gs']
        if c['rs'] > 1: attrs += ' rowspan="%d"' % c['rs']
        lignes_html.setdefault(c['ri'], []).append('<td%s style="%s">%s</td>' % (attrs, ';'.join(st), contenu))
    cg = ''.join('<col style="width:%.3f%%">' % (v / tot * 100) for v in cols)
    corps = ''.join('<tr>%s</tr>' % ''.join(v) for k, v in sorted(lignes_html.items()))
    html = '<table class="objet-tableau">%s%s</table>' % (cg, corps)
    return '{{< objet place="gauche=%.2f%% haut=%.2f%% largeur=%.2f%% hauteur=%.2f%%" taille="10" marges="0" >}}%s{{< /objet >}}' % (
        x / W * 100, y / H * 100, w / W * 100, h / H * 100, html)


# ------------------------------------------------------------------ principal
def main():
    src, sortie = sys.argv[1], sys.argv[2]
    nums = sorted(int(x) for x in sys.argv[3:])
    global SANS_ANIM
    SANS_ANIM = {int(x) for x in os.environ.get('SANS_ANIM', '').split(',') if x}
    os.makedirs(os.path.join(sortie, 'images'), exist_ok=True)
    prs = Presentation(src)
    W, H = prs.slide_width, prs.slide_height
    visibles = [s for s in prs.slides if s._element.get('show') != '0']
    cibles = {n: visibles[n - 1] for n in nums}
    ids_cibles = {id(s._element) for s in cibles.values()}

    # 1) analyse + plan de rendu
    plan = {}          # n -> liste d'éléments
    for n, s in cibles.items():
        st = Styles(prs, s); tx = Texte(st)
        fl = feuilles(arbre(s))
        animes = set()
        if n in SANS_ANIM:      # objets animés exclus : la slide garde ses calques {{< anim >}}
            tm = s._element.find(qn('p:timing'))
            if tm is not None: animes = {t.get('spid') for t in tm.iter(qn('p:spTgt'))}
        def anime(el, grp):
            for e in list(grp) + [el]:
                c = e.find('.//' + qn('p:cNvPr'))
                if c is not None and c.get('id') in animes: return True
            return False
        fond = []
        for chemin, el, grp in fl:     # photos plein cadre du dessous = fond
            if len(chemin) == 1 and el.tag == qn('p:pic'):
                x, y, w, h = boite(xfrm_of(el))
                cx0, cy0, cx1, cy1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
                if (cx1 - cx0) * (cy1 - cy0) >= 0.95 * W * H: fond.append(chemin); continue
            break
        anims = animations(s) if n not in SANS_ANIM else {}
        items = []
        for chemin, el, grp in fl:
            if chemin in fond: continue
            if animes and anime(el, grp) and not (el.tag == qn('p:sp') and tx.extraire(el)): continue
            an = {}
            for e_ in list(grp) + [el]:
                c_ = e_.find('.//' + qn('p:cNvPr'))
                if c_ is not None and c_.get('id') in anims:
                    for kk, vv in anims[c_.get('id')].items(): an[kk] = vv
            it = {'anim': attrs_anim(an), 'chemin': chemin, 'nom': (el.find('.//' + qn('p:cNvPr')).get('name') if el.find('.//' + qn('p:cNvPr')) is not None else loc(el)), 'tag': loc(el)}
            if el.tag == qn('p:sp'):
                info = tx.extraire(el)
                if info:
                    xf = xfrm_of(el)
                    if xf is None:     # placeholder sans position : hérite du layout / masque
                        inf = ph_info(el)
                        for cont in (st.layout._element, st.master._element):
                            p = trouver_ph(cont, *inf) if inf else None
                            if p is not None and xfrm_of(p) is not None: xf = xfrm_of(p); break
                    if xf is not None:
                        b = transforme(grp, boite(xf))
                        rot = int(xf.get('rot', '0')) / 60000
                        it['texte'] = {'info': info, 'boite': b, 'rot': rot}
            tbl = el.find('.//' + qn('a:tbl')) if el.tag == qn('p:graphicFrame') else None
            if tbl is not None:     # tableau : le quadrillage en image, le texte de chaque case en zone de texte
                x0, y0, _, _ = transforme(grp, boite(xfrm_of(el)))
                cols = [int(g.get('w')) for g in tbl.find(qn('a:tblGrid'))]
                rows = tbl.findall(qn('a:tr')); hs = [int(r.get('h')) for r in rows]
                cells = []; y = y0
                for ri, tr in enumerate(rows):
                    x = x0
                    for ci, tc in enumerate(tr.findall(qn('a:tc'))):
                        if tc.get('hMerge') != '1' and tc.get('vMerge') != '1':
                            gs = int(tc.get('gridSpan', '1')); rs = int(tc.get('rowSpan', '1'))
                            w = sum(cols[ci:ci + gs]); h = sum(hs[ri:ri + rs])
                            tcpr = tc.find(qn('a:tcPr'))
                            fake = etree.fromstring('<p:sp xmlns:p="%s" xmlns:a="%s"><p:nvSpPr><p:cNvPr id="0" name="case"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr/></p:sp>' % (P, A))
                            tb = copy.deepcopy(tc.find(qn('a:txBody'))); tb.tag = qn('p:txBody'); fake.append(tb)
                            bpr = tb.find(qn('a:bodyPr'))
                            if bpr is None: bpr = etree.SubElement(tb, qn('a:bodyPr')); tb.insert(0, bpr)
                            g = (lambda k, d: tcpr.get(k, d) if tcpr is not None else d)
                            bpr.set('lIns', g('marL', '91440')); bpr.set('rIns', g('marR', '91440'))
                            bpr.set('tIns', g('marT', '45720')); bpr.set('bIns', g('marB', '45720'))
                            bpr.set('anchor', g('anchor', 't'))
                            info = tx.extraire(fake)
                            cells.append({'info': info, 'tcpr': tcpr, 'ri': ri, 'ci': ci, 'gs': gs, 'rs': rs, 'bpr': dict(bpr.attrib)})
                        x += cols[ci]
                    y += hs[ri]
                xf_ = xfrm_of(el); bx = transforme(grp, boite(xf_))
                it['tableau'] = {'cells': cells, 'cols': cols, 'boite': bx}
            elif el.tag == qn('p:graphicFrame') or loc(el) == 'AlternateContent':
                it['alerte'] = 'graphique / SmartArt / objet incorporé : rendu en image (texte compris)'
            items.append(it)
        plan[n] = {'fond': fond, 'items': items, 'tx': tx}

    # 2) présentation de rendu : fonds + un exemplaire par élément
    rp = Presentation(src)
    vis_r = [s for s in rp.slides if s._element.get('show') != '0']
    keep = {vis_r[n - 1]._element for n in nums}
    lst = rp.slides._sldIdLst
    for sid in list(lst):
        sl = rp.part.related_part(sid.rId).slide
        if sl._element not in keep:
            rp.part.drop_rel(sid.rId); lst.remove(sid)
    origs = {n: vis_r[n - 1] for n in nums}
    from pptx.opc.packuri import PackURI
    for i, n in enumerate(nums): origs[n].part.partname = PackURI('/ppt/slides/slide%d.xml' % (5000 + i))
    pages = []          # (n, 'fond' | index item)
    copies = []
    for n in nums:
        for k, it in enumerate(plan[n]['items']):
            for c in ('000000', 'FFFFFF'):
                copies.append((n, (k, c), dupliquer(rp, origs[n])))
    for n in nums:      # les slides d'origine deviennent les fonds
        s = origs[n]; tree = arbre(s)
        for pos, c in enumerate(kids(tree)):
            if (pos,) not in plan[n]['fond']: tree.remove(c)
    for n, (k, coul), s in copies:
        it = plan[n]['items'][k]
        fond_transparent(s, coul)
        leaf = garder_chemin(arbre(s), it['chemin'])
        if 'texte' in it: vider_texte(leaf)
    ordre = [('fond', n) for n in nums] + [(n, k) for n, k, s in copies]
    # ordre réel des slides dans rp : d'abord les fonds (ordre d'origine), puis les copies
    tmp = tempfile.mkdtemp()
    rp.save(os.path.join(tmp, 'rendu.pptx'))
    subprocess.run(['soffice', '-env:UserInstallation=file:///tmp/lo_%d' % os.getpid(), '--headless', '--convert-to', 'pdf', '--outdir', tmp, os.path.join(tmp, 'rendu.pptx')],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    subprocess.run(['pdftocairo', '-png', '-scale-to-x', str(int(W / EMU_IN * DPI)), '-scale-to-y', str(int(H / EMU_IN * DPI)), os.path.join(tmp, 'rendu.pdf'), os.path.join(tmp, 'pg')], check=True)
    fichiers = sorted([f for f in os.listdir(tmp) if f.startswith('pg')], key=lambda f: int(re.findall(r'\d+', f)[0]))
    assert len(fichiers) == len(ordre), (len(fichiers), len(ordre))

    res = {}
    compteur = {n: 0 for n in nums}
    fichier_de = {k: os.path.join(tmp, f) for k, f in zip(ordre, fichiers)}

    def charge(key):
        im = Image.open(fichier_de[key]).convert('RGBA')
        im = im.crop((0, 0, int(W / EMU_IN * DPI), int(H / EMU_IN * DPI)))
        b = key[1]
        coul = (0, 0, 0, 255) if isinstance(b, tuple) and b[1] == '000000' else (255, 255, 255, 255)
        return Image.alpha_composite(Image.new('RGBA', im.size, coul), im).convert('RGB')
    rendus = type('R', (), {'__getitem__': lambda self, k: charge(k)})()
    for n in nums:
        nn = '%02d' % n
        fond = rendus[('fond', n)]
        fond.resize((1920, 1080), Image.LANCZOS).save(os.path.join(sortie, 'images', '%s-fond.jpg' % nn), quality=88)
        lignes = []; alertes = []
        tx = plan[n]['tx']; tx.W = W
        for k, it in enumerate(plan[n]['items']):
            if 'tableau' in it:
                lignes.append(tableau_html(tx, it['tableau'], W, H).replace(' >}}<table', it['anim'] + ' >}}<table', 1)); continue
            noir = np.asarray(rendus[(n, (k, '000000'))], dtype=np.float32)
            blanc = np.asarray(rendus[(n, (k, 'FFFFFF'))], dtype=np.float32)
            alpha = np.clip(1 - (blanc - noir).mean(axis=2) / 255, 0, 1)
            alpha[-1, :] = alpha[-2, :]; alpha[:, -1] = alpha[:, -2]    # bord de page mal anticrénelé
            rgb = np.where(alpha[..., None] > 0.004, np.clip(noir / np.maximum(alpha[..., None], 1e-3), 0, 255), 0)
            im = Image.fromarray(np.dstack([rgb, alpha * 255]).round().astype(np.uint8), 'RGBA')
            al = np.array(im.split()[3])
            ys, xs = np.where(al > 10)
            if len(xs):
                x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
                pw, ph = im.size
                cr = im.crop((x0, y0, x1, y1))
                compteur[n] += 1
                opaque = np.array(cr.split()[3]).min() >= 250
                nom = '%s-objet-%d.%s' % (nn, compteur[n], 'jpg' if opaque else 'png')
                if opaque: cr.convert('RGB').save(os.path.join(sortie, 'images', nom), quality=88)
                else: cr.save(os.path.join(sortie, 'images', nom), optimize=True)
                place = 'gauche=%.2f%% haut=%.2f%% largeur=%.2f%% hauteur=%.2f%%' % (x0 / pw * 100, y0 / ph * 100, (x1 - x0) / pw * 100, (y1 - y0) / ph * 100)
                lignes.append('{{< objet src="images/%s" alt="%s" place="%s"%s />}}' % (nom, it['nom'].replace('"', "'"), place, it['anim']))
            if 'alerte' in it: alertes.append('%s : %s' % (it['nom'], it['alerte']))
            if 'tableau' in it:
                lignes.append(tableau_html(tx, it['tableau'], W, H))
                continue
            for t in ([it['texte']] if 'texte' in it else []):
                info = t['info']
                base, md, algn, ls = tx.markdown(info)
                x, y, w, h = t['boite']; rot = t['rot']
                vert = info['body'].get('vert', 'horz')
                if vert in ('vert', 'vert270', 'eaVert', 'wordArtVert'):
                    rot += 90 if vert in ('vert', 'eaVert', 'wordArtVert') else 270
                    cx, cy = x + w / 2, y + h / 2; w, h = h, w; x, y = cx - w / 2, cy - h / 2
                bp = info['body']
                ins = [int(bp.get(k, d)) for k, d in (('tIns', 45720), ('rIns', 91440), ('bIns', 45720), ('lIns', 91440))]
                attrs = ['place="gauche=%.2f%% haut=%.2f%% largeur=%.2f%% hauteur=%.2f%%"' % (x / W * 100, y / H * 100, w / W * 100, h / H * 100)]
                if abs(rot % 360) > 0.05: attrs.append('rotation="%s"' % fmt_pt(rot % 360))
                attrs.append('taille="%s"' % fmt_pt(base['sz']))
                if base['c'] and base['c'] != '#000000': attrs.append('couleur="%s"' % base['c'])
                if base['b']: attrs.append('poids="bold"')
                if tx.fort:
                    if tx.fort['sz'] != base['sz']: attrs.append('gras="%s"' % fmt_pt(tx.fort['sz']))
                    if tx.fort['c'] != base['c']: attrs.append('couleur-gras="%s"' % tx.fort['c'])
                if base['i']: attrs.append('italique="1"')
                if base['f'] and base['f'] not in ('Calibri',): attrs.append('police="%s"' % base['f'])
                a = {'ctr': 'center', 'r': 'right', 'just': 'justify', 'dist': 'justify'}.get(algn)
                if a: attrs.append('align="%s"' % a)
                anc = {'ctr': 'milieu', 'b': 'bas'}.get(bp.get('anchor', 't'))
                if anc: attrs.append('ancre="%s"' % anc)
                il = 1.2 * ls * (1 - info['reduc'])
                if abs(il - 1.2) > 0.01: attrs.append('interligne="%s"' % fmt_pt(il))
                if ins != [45720, 91440, 45720, 91440]:
                    attrs.append('marges="%s"' % ' '.join('%.2f%%' % (v / W * 100) for v in ins))
                if bp.get('wrap') == 'none': attrs.append('sans-retour="1"')
                attrs.append('ajuster="%s"' % ('0.5' if info.get('auto') else '0.75'))
                lignes.append('{{< objet %s%s >}}%s{{< /objet >}}' % (' '.join(attrs), it['anim'], md))
        res[nn] = {'ligne': '<!-- : scene=images/%s-fond.jpg -->' % nn, 'objets': lignes, 'alertes': alertes}
    json.dump(res, open(os.path.join(sortie, 'scenes.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    if not os.environ.get("GARDER"): shutil.rmtree(tmp)
    else: print("tmp", tmp)
    for nn, r in res.items():
        print(nn, len(r['objets']), 'objets', ('ALERTES: ' + '; '.join(r['alertes'])) if r['alertes'] else '')


if __name__ == '__main__':
    main()
