# -*- coding: utf-8 -*-
"""R47 零风险清理：删填充表格块 + 修标题语法 + 去正文品牌破损"""
import io, json, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')

SUB = [
 ('How It comparisons to Alternatives', 'How It Compares to Alternatives'),
 ('## Detailed Feature analysis', '## Detailed Feature Analysis'),
 ('## Detailed Pricing and Value analysis', '## Detailed Pricing and Value Analysis'),
 ('## Real-World use cases and Success Stories', '## Real-World Use Cases and Success Stories'),
 ('## Best use cases and Who Should Use It', '## Best Use Cases and Who Should Use It'),
 ('## Performance Testing and benchmarks', '## Performance Testing and Benchmarks'),
 ('### supports & reliability', '### Support & Reliability'),
 ('### integration & Developer Experience', '### Integration & Developer Experience'),
 ('### integration and API Capabilities', '### Integration and API Capabilities'),
 ('### response time and Latency', '### Response Time and Latency'),
 ('### Output Quality consistency', '### Output Quality Consistency'),
 ('### functionality & Output Quality', '### Functionality & Output Quality'),
 ('### What Is Cursor?', '### What Is Cursor?'),
 (' in 2026. | AIToolCrux', ' in 2026.'),
 ('| AIToolCrux in 2026.', 'in 2026.'),
 ('AIToolCrux in 2026.', 'in 2026.'),
]

COVER_RE = re.compile(r'### What this covers\s*\n+.*?\n(?=\*\*Bottom line:\*\*|\*\*TL;DR|## )', re.S)


def clean(c):
    stats = {}
    if '### What this covers' in c:
        c2 = COVER_RE.sub('', c, count=1)
        stats['cover'] = 1 if c2 != c else 0
        c = c2
    for old, new in SUB:
        if old == new: continue
        n = c.count(old)
        if n:
            c = c.replace(old, new); stats['sub:' + old[:34]] = n
    return c, stats


d = json.load(io.open('data/posts.json', encoding='utf-8'))
tot = {}
res = []
for p in d:
    c2, st = clean(p['content'])
    if st:
        res.append((p['slug'], len(p['content']), len(c2), st))
    for k, v in st.items(): tot[k] = tot.get(k, 0) + v
    p['content'] = c2

io.open('data/posts.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=2))
print('改动文章', len(res))
for k, v in sorted(tot.items(), key=lambda x: -x[1]): print('  %-40s %d' % (k, v))
print('\n样例:')
for sl, a, b, st in res[:5]: print('  %s %d->%d %s' % (sl, a, b, list(st.keys())[:3]))
