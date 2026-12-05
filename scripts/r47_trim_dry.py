# -*- coding: utf-8 -*-
"""R47 模板垃圾删除：dry-run（截断 AI 套话扩写段）"""
import io, json, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
SIG = "In today's rapidly evolving AI landscape"
rows = []
for p in d:
    c = p['content']
    i = c.find('## Introduction')
    if i < 0:
        continue
    tail = c[i:i + 400]
    if SIG not in c[i:] and 'rapidly evolving' not in tail:
        continue
    # 尾部是否含唯一有价值块
    tail_h = re.findall(r'^## .+$', c[i:], re.M)
    rows.append((p['slug'], len(c), i, len(c) - i, len(tail_h), tail_h[:6], tail_h[-4:]))
print('候选', len(rows))
for sl, L, i, tl, nh, h1, h2 in rows[:14]:
    print('%6d | cut@%6d tail=%6d h=%2d | %s' % (L, i, tl, nh, sl))
    print('      head:', ' / '.join(h1[:5]))
    print('      last:', ' / '.join(h2))
