#!/usr/bin/env python3
"""Remplace, dans un index.md, chaque slide « capture=images/NN-slide.jpg » par sa scène reconstruite.
Usage : inserer.py index.md scenes.json
 - la ligne <!-- : capture=… --> devient <!-- : scene=images/NN-fond.jpg -->, suivie des {{< objet >}}
 - dans les notes, la partie « Texte de la slide » (copie du texte de la capture) est retirée : le texte est sur la slide
"""
import re, sys, json

md, js = sys.argv[1], sys.argv[2]
t = open(md, encoding='utf8').read()
scenes = json.load(open(js, encoding='utf8'))
parts = re.split(r'(?m)^(<!-- =+ SLIDE (\d+)[^\n]*-->)\n', t)
out = [parts[0]]
faits = []
for i in range(1, len(parts), 3):
    entete, num, corps = parts[i], int(parts[i + 1]), parts[i + 2]
    nn = '%02d' % num
    m = re.search(r'(?m)^<!-- :([^\n]*?)\bcapture=\S+([^\n]*)-->[ \t]*$', corps)
    if m and nn in scenes:
        reste = (m.group(1) + m.group(2)).split()
        ligne = '<!-- : ' + ' '.join(['scene=images/%s-fond.jpg' % nn] + reste) + ' -->'
        bloc = ligne + '\n\n' + '\n'.join(scenes[nn]['objets'])
        corps = corps[:m.start()] + bloc + corps[m.end():]
        # notes : retirer « Texte de la slide » (jusqu'à la fin du bloc de notes)
        corps = re.sub(r'\n\*\*Texte de la slide\*\*\n.*?(?=\n</details>)', '', corps, flags=re.S)
        # bloc de notes devenu vide
        corps = re.sub(r'\n<details class="teacher-notes">\s*<summary>Notes</summary>\s*</details>\n', '\n', corps)
        faits.append(num)
    out.append(entete + '\n' + corps)
open(md, 'w', encoding='utf8').write(''.join(out))
print('slides reconstruites :', faits)
