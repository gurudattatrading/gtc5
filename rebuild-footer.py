#!/usr/bin/env python3
"""Rebuilds the footer columns of every page from footer-links.json (single source of truth) and applies the footer CSS.
Idempotent: safe to run again after editing footer-links.json.   Usage: python3 rebuild-footer.py"""
import re, json, glob, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open('footer-links.json', encoding='utf-8'))
def ul(items): return '<ul>' + ''.join(f'<li><a href="{h}">{n}</a></li>' for h, n in items) + '</ul>'
def det(title, items, cls='ft-col'): return f'<details class="{cls}" open><summary>{title}</summary>{ul(items)}</details>'
NEW_TAIL = (det('Calculators &amp; tools', cfg['tools']) + det('Manufacturers &amp; supply', cfg['manufacturers'])
            + det('Service areas', cfg['areas']) + det('Spring guides &amp; references', cfg['guides'], 'ft-col wide'))
CSS = [
 (".ft-cols{display:grid;grid-template-columns:1.4fr 1fr;gap:30px;max-width:1000px;margin:20px auto 16px;text-align:left;padding:0 20px}",
  ".ft-cols{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px 28px;max-width:1200px;margin:20px auto 16px;text-align:left;padding:0 20px;align-items:start}"),
 (".ft-col ul{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:7px 18px}",
  ".ft-col ul{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:1fr;gap:8px 18px}.ft-col li{min-width:0}.ft-col a{overflow-wrap:anywhere}"),
 (".ft-col.guides ul{grid-template-columns:1fr 1fr}",
  ".ft-col.wide{grid-column:1/-1}.ft-col.wide ul{grid-template-columns:repeat(4,minmax(0,1fr))}@media(min-width:769px) and (max-width:1000px){.ft-cols{grid-template-columns:repeat(2,minmax(0,1fr))}.ft-col.wide ul{grid-template-columns:repeat(2,minmax(0,1fr))}}"),
 (".ft-col ul{grid-template-columns:1fr 1fr;gap:10px 14px}",
  ".ft-col ul,.ft-col.wide ul{grid-template-columns:1fr 1fr;gap:10px 14px}"),
]
changed = skipped = 0
for f in sorted(glob.glob('**/*.html', recursive=True)):
    s = open(f, encoding='utf-8').read()
    m = re.search(r'(<div class="ft-cols">)(.*?)(</div>\s*<script>if\(matchMedia)', s, re.S)
    if not m: continue
    prod = re.search(r'<details class="ft-col"[^>]*>\s*<summary>Product categories</summary>.*?</details>', m.group(2), re.S)
    if not prod: print('no product column in', f); continue
    s2 = s[:m.start(2)] + prod.group(0) + NEW_TAIL + s[m.end(2):]
    for old, new in CSS:
        if new in s2: continue
        assert s2.count(old) == 1, (f, old[:40], s2.count(old))
        s2 = s2.replace(old, new)
    if s2 != s: open(f, 'w', encoding='utf-8').write(s2); changed += 1
    else: skipped += 1
print('footer rebuilt in', changed, 'files; already up to date:', skipped)
