#!/usr/bin/env python3
"""Remplace, dans un index.md, des slides par leur scène reconstruite (fond PowerPoint + objets).
Usage : inserer2.py index.md scenes.json [--toutes]
 - la ligne de mise en page devient <!-- : scene=images/NN-fond.jpg --> (texte-clic conservé)
 - le contenu de la slide est remplacé par les {{< objet >}} ; sont conservés : les notes
   (<details class="teacher-notes">), les calques {{< anim >}} et le séparateur ---
 - dans les notes, la partie « Texte de la slide » est retirée (le texte est sur la slide)
"""
import re, sys, json

md, js = sys.argv[1], sys.argv[2]
t = open(md, encoding='utf8').read()
scenes = json.load(open(js, encoding='utf8'))
parts = re.split(r'(?m)^(<!-- =+ SLIDE (\d+)[^\n]*-->)\n', t)
out = [parts[0]]
faits = []
ANIM = re.compile(r'\{\{<\s*anim\b(?:(?!>\}\}).)*/>\}\}|\{\{<\s*anim\b.*?\{\{<\s*/anim\s*>\}\}', re.S)
NOTES = re.compile(r'<details class="teacher-notes">.*?</details>', re.S)
for i in range(1, len(parts), 3):
    entete, num, corps = parts[i], int(parts[i + 1]), parts[i + 2]
    nn = '%02d' % num
    if nn in scenes:
        m = re.search(r'(?m)^<!-- :([^\n]*)-->[ \t]*$', corps)
        drapeaux = []
        if m and re.search(r'\btexte-clic\b', m.group(1)): drapeaux.append('texte-clic')
        sep = '\n---\n' if re.search(r'\n---\s*$', corps) else ''
        anims = ANIM.findall(corps)
        notes = []
        for n_ in NOTES.findall(corps):
            n_ = re.sub(r'\n\*\*Texte de la slide\*\*\n.*?(?=\n</details>)', '', n_, flags=re.S)
            if re.sub(r'<details class="teacher-notes">\s*<summary>Notes</summary>\s*</details>', '', n_).strip():
                notes.append(n_)
        ligne = '<!-- : ' + ' '.join(['scene=images/%s-fond.jpg' % nn] + drapeaux) + ' -->'
        blocs = [ligne, '\n'.join(scenes[nn]['objets'])] + anims + notes
        corps = '\n' + '\n\n'.join(b for b in blocs if b) + '\n' + sep + '\n'
        faits.append(num)
    out.append(entete + '\n' + corps)
open(md, 'w', encoding='utf8').write(''.join(out))
print('slides reconstruites :', faits)
