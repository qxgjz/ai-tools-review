# -*- coding: utf-8 -*-
"""R48 模板块客观判定：同标题块跨文章 5-gram Jaccard 相似度中位数"""
import io, json, re, os, itertools, statistics, collections
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
H2 = re.compile(r'^## .+$', re.M)
SIG = "rapidly evolving"


def blocks(c):
    idx = [(m.start(), m.group(0).strip()) for m in H2.finditer(c)]
    out = {}
    for k, (s, t) in enumerate(idx):
        e = idx[k + 1][0] if k + 1 < len(idx) else len(c)
        out.setdefault(t, []).append(c[s:e])
    return out


def grams(txt, n=5):
    w = re.findall(r"[a-z0-9']+", txt.lower())
    return set(tuple(w[i:i + n]) for i in range(len(w) - n + 1))


cands = [p for p in d if '## Introduction' in p['content'] and SIG in p['content'][p['content'].find('## Introduction'):]]
titles = collections.defaultdict(list)
for p in cands:
    for t, arr in blocks(p['content']).items():
        titles[t].append(arr[0])

rows = []
for t, arr in titles.items():
    if len(arr) < 10:
        continue
    gs = [grams(a[:1500]) for a in arr]
    sims = []
    # 抽 40 对，控制开销
    pairs = list(itertools.combinations(range(len(gs)), 2))[:40]
    for i, j in pairs:
        a, b = gs[i], gs[j]
        if a and b:
            sims.append(len(a & b) / len(a | b))
    if sims:
        rows.append((statistics.median(sims), len(arr), t))

rows.sort(reverse=True)
print('=== 同标题块跨文章 5-gram 相似度中位数（>0.30 判模板） ===')
for med, n, t in rows:
    print('%5.3f  n=%2d  %s' % (med, n, t))

# 每篇的价值块覆盖检查
KEEP = ['## TL;DR', '## Quick Answer', '## Key Takeaways', '## At a Glance', '## In Simple Terms',
        '## Score Breakdown by Dimension', '## Pros and Cons', '## Pricing Plans',
        '## How It Compares to Alternatives', '## How We Tested', '## Top Alternatives to Consider',
        '## Best Use Cases and Who Should Use It', '## Frequently Asked Questions', '## FAQ',
        '## Final Verdict', '## Related Reading', '## Related Articles You Might Find Useful',
        '## Related AI Tools', '## Sources', '## Conclusion']
print('\n=== 价值块缺失的候选（按篇） ===')
for p in cands:
    bs = set(blocks(p['content']).keys())
    miss = [k for k in KEEP if k not in bs and not any(x.startswith(k) for x in bs)]
    if miss:
        print(p['slug'], '| missing:', ', '.join(miss))
