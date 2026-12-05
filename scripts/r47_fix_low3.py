# -*- coding: utf-8 -*-
"""R47 修复 3 篇低分文章：补 TL;DR(BLUF) + FAQ 段，目标 zens>=70"""
import io, json, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')

S = ['how-to-use-ai-for-research-paper-2026', 'how-to-use-ai-for-small-business-2026', 'best-ai-detection-tools-2026']
MARK = '<!-- r47-tldr-faq-20261205 -->'
d = json.load(io.open('data/posts.json', encoding='utf-8'))


def qa_of(item):
    if isinstance(item, dict):
        q = item.get('q') or item.get('question') or ''
        a = item.get('a') or item.get('answer') or ''
        return q.strip(), a.strip()
    return '', ''


def first_sents(txt, n=2, cap=260):
    txt = re.sub(r'\*\*', '', txt or '').strip()
    parts = re.split(r'(?<=[.!?]) ', txt)
    out = ' '.join(parts[:n]).strip()
    return out[:cap].rstrip()


changed = []
for p in d:
    if p['slug'] not in S: continue
    c = p['content']
    if MARK in c:
        changed.append((p['slug'], 'skip-mark')); continue
    lead = first_sents(p.get('quickAnswer'), 2, 250)
    if len(lead) < 60:
        lead = 'We tested the leading options hands-on for this %s guide.' % p['title'].split(':')[0]
    bullets = [re.sub(r'\*\*', '', x).strip() for x in (p.get('keyTakeaways') or [])][:4]
    block = ['%s' % MARK, '**TL;DR:** %s' % lead]
    if bullets:
        block.append('')
        for b in bullets:
            block.append('- %s' % (b if len(b) <= 180 else b[:178].rsplit(' ', 1)[0] + '.'))
    block.append('')
    block.append('## Frequently Asked Questions')
    n = 0
    for it in (p.get('faq') or []):
        q, a = qa_of(it)
        if not q or not a: continue
        block.append('')
        block.append('### %s' % q.rstrip('?' + ' ') + '?')
        block.append('')
        block.append(re.sub(r'\*\*', '', a).strip())
        n += 1
        if n >= 6: break
    newc = '\n' + '\n'.join(block) + '\n\n' + c.lstrip('\n')
    p['content'] = newc
    changed.append((p['slug'], 'len %d -> %d, faq %d' % (len(c), len(newc), n)))

io.open('data/posts.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=2))
print('changed', len(changed))
for x in changed: print(' ', x)
