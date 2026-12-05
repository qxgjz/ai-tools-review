# -*- coding: utf-8 -*-
"""列出所有需要人工补全的 title"""
import io, json, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
TW = {'vs', 'vs.', 'and', 'or', 'for', 'the', 'a', 'an', 'with', 'to', 'of', 'in', 'on',
      'from', 'that', 'which', 'is', 'are', '&', '-', ':', '|', 'taking', 'you', 'your', 'should'}
out = []
for p in d:
    t = re.sub(r'\s*\|\s*AIToolCrux\s*$', '', (p['title'] or '').strip().strip('"'))
    lastw = t.split()[-1].lower().rstrip('.,:;') if t.split() else ''
    unbalanced = t.count('(') != t.count(')')
    if lastw in TW or unbalanced or t.endswith('...'):
        out.append((len(t), p['slug'], t, lastw, unbalanced))
print('SUSPECT', len(out))
for n, sl, t, w, ub in out:
    print('%3d | %-45s | %s' % (n, sl, t))
