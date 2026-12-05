# -*- coding: utf-8 -*-
"""R47 模板垃圾模式普查"""
import io, json, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
PAT = {
 'what_this_covers': '### What this covers',
 'QA_dup': None,
 'comparisons_typo': 'How It comparisons to Alternatives',
 'detailed_caps': '## Detailed Feature analysis',
 'brand_in_tldr': 'AIToolCrux in 2026.',
 'supports_lower': '### supports & reliability',
 'integration_lower': '### integration &',
 'tldr_marker': '<!-- r31-tldr-20261024 -->',
}
cnt = {k: 0 for k in PAT}
qa_dup = 0
for p in d:
    c = p['content']
    for k, v in PAT.items():
        if v and v in c: cnt[k] += 1
    if c.count('## Quick Answer') > 1: qa_dup += 1
cnt['QA_dup'] = qa_dup
print('TOTAL', len(d))
for k, v in cnt.items(): print('  %-22s %d' % (k, v))
print('\n字数分布:')
for th in [10000, 20000, 30000, 40000, 60000, 80000]:
    print('  >%5d : %d' % (th, sum(1 for p in d if len(p['content']) > th)))
