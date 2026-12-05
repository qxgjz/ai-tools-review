# -*- coding: utf-8 -*-
"""R48 抽样：打印模板候选块的前 400 字符，判断是否纯套话"""
import io, json, re, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
H2 = re.compile(r'^## .+$', re.M)
TARGET = ['## Introduction', '## Detailed Feature Analysis', '## Performance Testing and Benchmarks',
          '## Detailed Pricing and Value Analysis', '## Real-World Use Cases and Success Stories',
          '## Advanced Features and Hidden Capabilities', '## Industry Trends and Market analysis',
          '## Expert Insights and Professional Perspectives', '## Detailed Comparison with Leading Alternatives',
          '## Future Outlook and What to Expect', '## Deep Dive Our Detailed analysis']

def blocks(c):
    idx = [(m.start(), m.group(0).strip()) for m in H2.finditer(c)]
    out = []
    for k, (s, t) in enumerate(idx):
        e = idx[k + 1][0] if k + 1 < len(idx) else len(c)
        out.append((t, c[s:e]))
    return out

for slug in ['creatium-coach-review-2025', 'cursor-review-2026', 'best-ai-chatbots-2026']:
    p = next((x for x in d if x['slug'] == slug), None)
    if not p:
        continue
    print('\n==========', slug, 'len', len(p['content']))
    for t, txt in blocks(p['content']):
        if t in TARGET:
            print('\n---', t, 'len', len(txt))
            print(txt[:400].replace('\n', ' | '))
