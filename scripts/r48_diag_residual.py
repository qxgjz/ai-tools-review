# -*- coding: utf-8 -*-
"""R48 诊断 2 篇残留模板 + 列出其 H2 结构"""
import io, json, re, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
for sl in ['stable-diffusion-review-2026', 'replit-review-2026']:
    p = next(x for x in d if x['slug'] == sl)
    c = p['content']
    print('\n=====', sl, 'len', len(c))
    for m in re.finditer(r'^## .+$', c, re.M):
        print('   @%6d %s' % (m.start(), m.group(0)[:80]))
    i = c.find('rapidly evolving')
    print('SIG @', i)
    print('CONTEXT:', c[max(0, i - 700):i + 200].replace('\n', ' | '))
