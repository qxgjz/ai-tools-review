# -*- coding: utf-8 -*-
"""R47 低分文章诊断 v2（带 front-matter，反映真实分）"""
import io, json, os, re, tempfile
from pathlib import Path
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
from zens_ink import content_qc

SLUGS = ['how-to-use-ai-for-research-paper-2026', 'how-to-use-ai-for-small-business-2026', 'best-ai-detection-tools-2026']
posts = json.load(io.open('data/posts.json', encoding='utf-8'))
tmp = Path(tempfile.mkdtemp(prefix='r47diag2_'))
for p in posts:
    if p['slug'] not in SLUGS: continue
    c = p['content']
    t = re.sub(r'<[^>]+>', '', c).replace('&nbsp;', ' ').replace('&amp;', '&')
    fm = '---\ntitle: %s\ndescription: %s\ndate: %s\nupdated: %s\n---\n\n' % (
        p['title'], p['excerpt'], p.get('date', '2026-01-01'), p.get('publishedAt', p.get('date', '2026-01-01')))
    f = tmp / (p['slug'] + '.md')
    f.write_text(fm + '# %s\n\n%s' % (p['title'][:60], t), encoding='utf-8')
    dr = content_qc.check_draft(f)
    has_tldr = bool(re.search(r'(TL;DR|tl;dr|Bottom line|In short:|Key takeaway)', c[:4000], re.I))
    has_faq = 'Frequently Asked' in c or 'FAQPage' in c or '/faq' in c.lower()
    print('=== %s | score=%s | TLDR_in_content=%s | FAQ_in_content=%s | qa_len=%d | takeaways=%d | faq_items=%d' % (
        p['slug'], dr.get('score'), has_tldr, has_faq, len(p.get('quickAnswer') or ''), len(p.get('keyTakeaways') or []), len(p.get('faq') or [])))
    for ch in dr.get('checks', []):
        if not ch.get('pass'): print('   FAIL:', ch.get('check'))
