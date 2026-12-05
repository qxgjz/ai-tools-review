# -*- coding: utf-8 -*-
"""R48 修正 Flesch 口径：剔除表格行/标题/列表/代码块/URL 后按正文段落计分"""
import io, json, re, os, statistics
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
SYL = re.compile(r'[aeiouy]+')


def syl(w):
    w = w.lower()
    n = len(SYL.findall(w))
    if w.endswith('e') and n > 1:
        n -= 1
    return max(1, n)


def prose(txt):
    t = re.sub(r'```[\s\S]*?```', ' ', txt)          # 代码块
    t = re.sub(r'<[^>]+>', ' ', t)                   # html 标签
    t = re.sub(r'!?\[[^\]]*\]\([^)]*\)', ' ', t)      # 链接/图片
    t = re.sub(r'https?://\S+', ' ', t)
    lines = []
    for ln in t.split('\n'):
        s = ln.strip()
        if not s: continue
        if s.startswith('|') or s.startswith('#'): continue   # 表格 / 标题
        if re.match(r'^[-*+]\s', s) or re.match(r'^\d+\.\s', s): continue  # 列表
        if re.match(r'^[:\-\s|]+$', s): continue
        lines.append(s)
    return ' '.join(lines)


def flesch(txt):
    t = prose(txt)
    sents = [s for s in re.split(r'[.!?]+(?=\s|$)', t) if len(re.findall(r"[A-Za-z]", s)) > 3]
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", t)
    if not sents or not words:
        return 0.0, 0.0, 0
    asl = len(words) / len(sents)
    fr = 206.835 - 1.015 * asl - 84.6 * sum(syl(w) for w in words) / len(words)
    longs = sum(1 for s in sents if len(re.findall(r"[A-Za-z][A-Za-z'-]*", s)) > 30)
    return fr, asl, longs


rows = []
for p in d:
    rows.append((p['slug'],) + flesch(p['content']))
frs = sorted(r[1] for r in rows)
print('N=%d  Flesch min=%.1f p25=%.1f median=%.1f p75=%.1f max=%.1f  <50_count=%d (%.0f%%)' % (
    len(frs), frs[0], frs[len(frs)//4], statistics.median(frs), frs[3*len(frs)//4], frs[-1],
    sum(1 for x in frs if x < 50), 100 * sum(1 for x in frs if x < 50) / len(frs)))
print('ASL median=%.1f  long_sent(>30w) total=%d' % (statistics.median([r[2] for r in rows]), sum(r[3] for r in rows)))
print('\nLOWEST 8:')
for r in sorted(rows, key=lambda x: x[1])[:8]:
    print('  %-46s Flesch=%5.1f ASL=%5.1f longs=%d' % (r[0][:46], r[1], r[2], r[3]))
print('\nBEST 5:')
for r in sorted(rows, key=lambda x: -x[1])[:5]:
    print('  %-46s Flesch=%5.1f ASL=%5.1f' % (r[0][:46], r[1], r[2]))
