# -*- coding: utf-8 -*-
"""R47 全库 title/meta 体检"""
import io, json, os, re, collections
base = r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review'
os.chdir(base)
d = json.load(io.open('data/posts.json', encoding='utf-8'))

DANGLING = {'vs','vs.','and','or','for','the','a','an','with','to','of','in','&','—','-',':',',','|'}
brand = [p for p in d if 'AIToolCrux' in p['title']]
print('TOTAL', len(d), '| title含品牌:', len(brand))

bad = []
for p in d:
    t = (p['title'] or '').strip()
    core = re.sub(r'\s*\|?\s*AIToolCrux\s*$', '', t).strip()
    last = core.split()[-1].lower().rstrip('.,:') if core.split() else ''
    if last in DANGLING or core.endswith('vs') or core.endswith('and') or core.endswith('or'):
        bad.append((p['slug'], t, len(t), last))
print('\n[断句残留 title]', len(bad))
for b in bad[:40]:
    print(' ', b)

dist = collections.Counter()
for p in d:
    n = len(p['title'] or '')
    dist['>60' if n > 60 else ('50-60' if n >= 50 else ('40-49' if n >= 40 else '<40'))] += 1
print('\n[title 长度分布]', dict(dist))

exdist = collections.Counter()
long_ex, short_ex, ellip = [], [], []
for p in d:
    e = (p.get('excerpt') or '').strip()
    n = len(e)
    exdist['>160' if n > 160 else ('155' if n > 155 else ('120-155' if n >= 120 else ('100-119' if n >= 100 else '<100')))] += 1
    if n > 155: long_ex.append((p['slug'], n))
    if n < 120: short_ex.append((p['slug'], n))
    if e.endswith('...') or e.endswith('…'):
        lastw = e.rstrip('.…').split()[-1] if e.rstrip('.…').split() else ''
        if len(lastw) <= 3: ellip.append((p['slug'], e[-60:], n))
print('\n[excerpt 长度分布]', dict(exdist))
print('[>155]', len(long_ex), long_ex[:15])
print('[<120]', len(short_ex), short_ex[:15])
print('[可疑截断...]', len(ellip))
for x in ellip[:20]: print(' ', x)
