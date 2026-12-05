# -*- coding: utf-8 -*-
"""句子长度与 Flesch 统计"""
import io, json, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')

S = ['how-to-use-ai-for-research-paper-2026', 'how-to-use-ai-for-small-business-2026', 'best-ai-detection-tools-2026']
d = json.load(io.open('data/posts.json', encoding='utf-8'))


def plain(c):
    t = re.sub(r'<[^>]+>', ' ', c)
    t = re.sub(r'\]\(https?://[^)]+\)', ']', t)
    t = re.sub(r'^#{1,6}\s+', '', t, flags=re.M)
    lines = [l for l in t.split('\n') if not l.strip().startswith('|') and not l.strip().startswith('<!--')]
    return ' '.join(lines)


def syl(w):
    w = w.lower(); v = 'aeiouy'; n = sum(1 for ch in w if ch in v)
    if len(w) > 2 and w.endswith('e'): n -= 1
    return max(1, n)


for p in d:
    if p['slug'] not in S: continue
    t = plain(p['content'])
    sents = [s.strip() for s in re.split(r'(?<=[.!?])\s+', t) if len(re.findall(r'[A-Za-z]', s)) > 3]
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", t)
    ws = [len(re.findall(r"[A-Za-z][A-Za-z'-]*", s)) for s in sents]
    sy = sum(syl(w) for w in words)
    fl = 206.835 - 1.015 * len(words) / max(len(sents), 1) - 84.6 * sy / max(len(words), 1)
    print('%s | sents %d | avg %.1f | >30w %d | max %d | Flesch %.1f' % (
        p['slug'], len(sents), sum(ws) / max(len(ws), 1), sum(1 for x in ws if x > 30), max(ws), fl))
