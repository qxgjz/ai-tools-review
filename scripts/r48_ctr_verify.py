# -*- coding: utf-8 -*-
"""R48 CTR 核验：页面 title/desc 长度 + 关键词 + SOP 合规判定"""
import io, json, re, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')

def check(label, title, desc, must_kw):
    t, dd = len(title), len(desc)
    t_ok = 50 <= t <= 60
    d_ok = 120 <= dd <= 155
    kw_ok = all(k.lower() in (title + ' ' + desc).lower() for k in must_kw)
    print('%-30s T=%3d %s | D=%3d %s | kw=%s' % (label, t, 'OK' if t_ok else 'FAIL', dd, 'OK' if d_ok else 'FAIL', 'OK' if kw_ok else 'MISS'))
    print('   title:', title)
    print('   desc :', desc)
    return t_ok and d_ok and kw_ok

src = io.open('app/methodology/page.tsx', encoding='utf-8').read()
m = re.search(r"export const metadata: Metadata = \{(.*?)\n\};", src, re.S)
blk = m.group(1)
t = re.search(r"title:\s*'([^']+)'", blk).group(1)
dd = re.search(r"description:\s*\n?\s*'([^']+)'", blk).group(1)
ok1 = check('methodology', t, dd, ['AI Tools', 'Score'])

d = json.load(io.open('data/posts.json', encoding='utf-8'))
p = next(x for x in d if x['slug'] == 'openai_astra_review')
ok2 = check('openai_astra_review', p['title'], p['excerpt'], ['OpenAI Astra', 'Review'])

print('\nPASS %d/2' % (int(ok1) + int(ok2)))
