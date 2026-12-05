# -*- coding: utf-8 -*-
"""R47 终验：title/excerpt 分布 + 抽样"""
import io, json, os, re, collections
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
td, ed = collections.Counter(), collections.Counter()
for p in d:
    n = len(p['title']); td['50-60' if 50 <= n <= 60 else ('61-70' if n <= 70 else ('40-49' if n >= 40 else '>70' if n > 70 else '<40'))] += 1
    m = len(p['excerpt']); ed['120-155' if 120 <= m <= 155 else ('110-119' if m >= 110 else ('156-165' if m <= 165 else '>165' if m > 165 else '<110'))] += 1
print('TOTAL', len(d))
print('title 分布', dict(td))
print('excerpt 分布', dict(ed))
print('含品牌后缀 title:', sum(1 for p in d if 'AIToolCrux' in p['title']))
print('title 以 ... 结尾:', sum(1 for p in d if p['title'].rstrip().endswith('...')))
print('\n--- 5 个高站位页当前 title/meta ---')
for sl in ['best-ai-chatbots-2026', 'microsoft-365-copilot-review-2026', 'best-ai-coding-tools-2026']:
    p = [x for x in d if x['slug'] == sl][0]
    print('[%s]\n  T(%d): %s\n  D(%d): %s' % (sl, len(p['title']), p['title'], len(p['excerpt']), p['excerpt']))
