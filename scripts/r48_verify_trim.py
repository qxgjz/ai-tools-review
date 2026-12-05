# -*- coding: utf-8 -*-
"""R48 删模板后核验：残留标志 / 空行 / 字数与 readingTime 一致性 / 全库 Flesch 分布"""
import io, json, re, os, statistics
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
P = 'data/posts.json'
d = json.load(io.open(P, encoding='utf-8'))

def syl(w):
    w = w.lower(); n = sum(1 for ch in w if ch in 'aeiouy')
    if w.endswith('e') and n > 1: n -= 1
    return max(1, n)

def stats(txt):
    txt2 = re.sub(r'<[^>]+>', ' ', txt)
    sents = [s for s in re.split(r'[.!?]+(?=\s)', txt2) if len(s.strip()) > 3]
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", txt2)
    if not words: return 0, 0, 0
    sy = sum(syl(w) for w in words)
    asl = len(words) / max(1, len(sents))
    fr = 206.835 - 1.015 * asl - 84.6 * sy / len(words)
    longs = sum(1 for s in sents if len(re.findall(r"[A-Za-z][A-Za-z'-]*", s)) > 30)
    return len(words), asl, fr, longs

# 1) 残留检查
bad_sig = [p['slug'] for p in d if 'rapidly evolving AI landscape' in p['content']]
bad_gap = [p['slug'] for p in d if '\n\n\n\n' in p['content']]
no_tldr = [p['slug'] for p in d if p['content'].count('## TL;DR') + p['content'].count('TL;DR') == 0]
print('residual_template_sig=%d %s' % (len(bad_sig), bad_sig[:5]))
print('quote_4nl=%d %s' % (len(bad_gap), bad_gap[:5]))
print('no_tldr=%d %s' % (len(no_tldr), no_tldr[:5]))

# 2) 字数一致性（33 篇被改的按内容差额判定）
mismatch = []
for p in d:
    w = len(re.findall(r"[A-Za-z][A-Za-z'-]*", re.sub(r'<[^>]+>', ' ', p['content'])))
    old = p.get('wordCount') or 0
    if abs(w - old) > max(400, int(old * 0.25)):
        mismatch.append((p['slug'], old, w))
print('wordCount_mismatch=%d' % len(mismatch))
for sl, o, w in mismatch[:6]:
    print('   %s old=%d actual=%d' % (sl, o, w))

# 3) 全库 Flesch 分布
allst = []
for p in d:
    r = stats(p['content'])
    allst.append((p['slug'],) + r)
frs = sorted(x[3] for x in allst)
print('\nFlesch: n=%d min=%.1f p25=%.1f median=%.1f p75=%.1f max=%.1f' % (
    len(frs), frs[0], frs[len(frs)//4], statistics.median(frs), frs[3*len(frs)//4], frs[-1]))
asls = [x[2] for x in allst]
print('avg_sentence_len: median=%.1f  >30words_long_sent_total=%d' % (statistics.median(asls), sum(x[4] for x in allst)))
print('best5_flesch:', [(round(x[3],1), x[0]) for x in sorted(allst, key=lambda y: -y[3])[:5]])
