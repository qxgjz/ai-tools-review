# -*- coding: utf-8 -*-
"""R47 低分文章逐项诊断"""
import io, json, os, re, tempfile
from pathlib import Path
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
from zens_ink import content_qc

SLUGS = ['how-to-use-ai-for-research-paper-2026', 'how-to-use-ai-for-small-business-2026', 'best-ai-detection-tools-2026']
posts = json.load(io.open('data/posts.json', encoding='utf-8'))
tmp = Path(tempfile.mkdtemp(prefix='r47diag_'))
for p in posts:
    if p['slug'] not in SLUGS: continue
    c = p['content']
    t = re.sub(r'<[^>]+>', '', c); t = t.replace('&nbsp;', ' ').replace('&amp;', '&')
    f = tmp / (p['slug'] + '.md')
    f.write_text('# %s\n\n%s' % (p['title'][:60], t), encoding='utf-8')
    dr = content_qc.check_draft(f)
    print('===', p['slug'], 'score', dr.get('score'), 'words', p.get('wordCount'), 'contentlen', len(c))
    for ch in dr.get('checks', []):
        flag = 'PASS' if ch.get('pass') else 'FAIL'
        print('  [%s] %s | %s' % (flag, ch.get('check'), str(ch.get('detail', ''))[:110]))
