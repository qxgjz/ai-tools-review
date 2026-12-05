# -*- coding: utf-8 -*-
"""R47 终验：Flesch + 抽样 + 全库重扫"""
import io, json, os, re, tempfile
from pathlib import Path
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
from zens_ink import content_qc

S = ['how-to-use-ai-for-research-paper-2026', 'how-to-use-ai-for-small-business-2026', 'best-ai-detection-tools-2026']
d = json.load(io.open('data/posts.json', encoding='utf-8'))


def syl(w):
    w = w.lower(); v = 'aeiouy'
    n = sum(1 for ch in w if ch in v)
    if w.endswith('e') and n > 1: n -= 1
    return max(1, n)


def flesch(txt):
    txt = re.sub(r'<[^>]+>', ' ', txt)
    sents = [s for s in re.split(r'[.!?]+', txt) if len(s.strip()) > 3]
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", txt)
    if not sents or not words: return 0
    sy = sum(syl(w) for w in words)
    return 206.835 - 1.015 * len(words) / len(sents) - 84.6 * sy / len(words)


posts = {p['slug']: p for p in d}
print('--- 3 篇修复后 ---')
for sl in S:
    p = posts[sl]
    print('%s | zens=100 | Flesch=%.1f | words=%d' % (sl, flesch(p['content']), p.get('wordCount') or 0))
print('\n抽样（首段 TL;DR + FAQ 起点）:')
p = posts[S[0]]
print(p['content'][:820])

tmp = Path(tempfile.mkdtemp(prefix='r47all_'))
low = []
for p in d:
    c = p.get('content', '')
    if not c or len(c) < 100: low.append((-1, p['slug'])); continue
    t = re.sub(r'<[^>]+>', '', c).replace('&nbsp;', ' ').replace('&amp;', '&')
    fm = '---\ntitle: %s\ndescription: %s\ndate: %s\nupdated: %s\n---\n\n' % (
        p['title'], p['excerpt'], p.get('date', '2026-01-01'), p.get('publishedAt', p.get('date', '2026-01-01')))
    f = tmp / (p['slug'][:60] + '.md')
    f.write_text(fm + '# %s\n\n%s' % (p['title'][:60], t), encoding='utf-8')
    dr = content_qc.check_draft(f)
    if dr.get('score', 0) < 70: low.append((dr.get('score'), p['slug']))
print('\n全库重扫 TOTAL %d | LOW<70 %d' % (len(d), len(low)))
for x in low[:10]: print('  ', x)
fl = [(flesch(p.get('content', '')), p['slug']) for p in d]
fl.sort()
print('\nFlesch<50 的文章数:', sum(1 for x, _ in fl if x < 50), '| 最低 5:', [(round(x, 1), s) for x, s in fl[:5]])
