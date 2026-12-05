# -*- coding: utf-8 -*-
"""R48 列出 HTML 正文格式文章的 <h2> 结构与模板块占比"""
import io, json, re, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
for sl in ['stable-diffusion-review-2026', 'replit-review-2026']:
    p = next(x for x in d if x['slug'] == sl)
    c = p['content']
    print('\n=====', sl, 'len', len(c))
    hs = [(m.start(), m.group(1).strip()) for m in re.finditer(r'<h2[^>]*>(.*?)</h2>', c, re.I | re.S)]
    print('h2 count', len(hs))
    for k, (s, t) in enumerate(hs):
        e = hs[k + 1][0] if k + 1 < len(hs) else len(c)
        print('   @%6d len=%6d  %s' % (s, e - s, re.sub(r'<[^>]+>', '', t)[:70]))

# 全库 HTML 正文文章统计
n_html = [p['slug'] for p in d if len(re.findall(r'<h2', p['content'], re.I)) >= 3 and p['content'].count('## ') < 10]
print('\nHTML-dominant articles:', len(n_html), n_html[:20])
