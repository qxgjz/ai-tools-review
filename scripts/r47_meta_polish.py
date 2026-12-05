# -*- coding: utf-8 -*-
"""R47 二次精修：excerpt 按句子边界截断，消除悬空尾词，补足过短"""
import io, json, os, re, sys
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
APPLY = '--apply' in sys.argv
posts = json.load(io.open('data/posts.json', encoding='utf-8'))

TAIL = {'vs', 'vs.', 'and', 'or', 'for', 'the', 'a', 'an', 'with', 'to', 'of', 'in', 'on',
        'from', 'that', 'which', 'is', 'are', '&', '-', ':', '|', 'find', 'by', 'as', 'at'}

def strip_md(s):
    s = re.sub(r'<!--.*?-->', ' ', s or '', flags=re.S)
    s = re.sub(r'!\[[^\]]*\]\([^)]*\)', ' ', s)
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = re.sub(r'[#>*_`|]', ' ', s)
    s = s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&mdash;', '—')
    return re.sub(r'\s+', ' ', s).strip()

def sentence_trim(text, lo=118, hi=152):
    """在句子边界截断；不足 lo 则退回词边界"""
    t = text.strip()
    if len(t) <= hi:
        return fix_tail(t)
    window = t[:hi]
    idx = max(window.rfind('. '), window.rfind('? '), window.rfind('! '))
    if idx + 1 >= lo:
        return fix_tail(window[:idx + 1].strip())
    # 词边界
    cut = window[:window.rfind(' ')] if ' ' in window else window
    words = cut.split()
    while words and (words[-1].lower().strip('.,:;') in TAIL or
                     len(re.sub(r'[^A-Za-z0-9]', '', words[-1])) <= 2):
        words.pop()
    out = ' '.join(words).rstrip(' ,;:-—.')
    return out + '.' if out else ''

def fix_tail(t):
    t = re.sub(r'\.{2,}$|…$', '', t).strip()
    words = t.split()
    while words and (words[-1].lower().strip('.,:;!?') in TAIL or
                     len(re.sub(r'[^A-Za-z0-9]', '', words[-1])) <= 2 and
                     words[-1].lower().strip('.,:;') not in {'ai', 'us', 'uk', 'vr', 'ar', '3d'}):
        words.pop()
    out = ' '.join(words).rstrip(' ,;:-—')
    if out and out[-1] not in '.!?':
        out += '.'
    if out.count('(') > out.count(')'):
        out = re.sub(r'\([^()]*$', '', out).rstrip(' ,;:-—.')
        out += '.'
    return out

def first_body(content):
    c = re.sub(r'<!--.*?-->', '', content or '', flags=re.S)
    i = c.find('## TL;DR')
    seg = c[i:] if i >= 0 else c
    seg = re.sub(r'^## TL;DR.*?(?=\n## |\n# |\Z)', '', seg, flags=re.S)
    for line in seg.split('\n'):
        line = strip_md(line)
        if len(line) >= 70 and not line.lower().startswith(('key takeaways', 'tl;dr')):
            return line
    return ''

changed = []
for p in posts:
    e0 = p.get('excerpt') or ''
    e = sentence_trim(e0)
    if len(e) < 118:
        extra = strip_md(p.get('quickAnswer') or '') or first_body(p.get('content') or '')
        extra = re.sub(r'^(Quick Answer:?|Last updated[^.]*\.)\s*', '', extra, flags=re.I)
        cand = sentence_trim((e + ' ' + extra).strip())
        e = cand if len(cand) >= 110 else e
    if len(e) > 155:
        e = sentence_trim(e, hi=152)
    if e != e0:
        changed.append((p['slug'], len(e0), len(e), e))
    p['excerpt'] = e

print('MODE', 'APPLY' if APPLY else 'DRY', '| changed', len(changed))
for sl, n0, n1, e in changed[:18]:
    print('  [%d->%d] %s :: %s' % (n0, n1, sl, e))

if APPLY:
    io.open('data/posts.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(posts, ensure_ascii=False, indent=2))
    chk = json.load(io.open('data/posts.json', encoding='utf-8'))
    bad = []
    for p in chk:
        e = p['excerpt']
        n = len(e)
        last = e.split()[-1].lower().strip('.,;:!?') if e.split() else ''
        if n > 155 or n < 110 or last in TAIL or re.search(r'\.{2}$|…$|Quick Answer', e):
            bad.append((p['slug'], n, e[-50:]))
    print('\nVERIFY TOTAL %d | 异常 %d' % (len(chk), len(bad)))
    for b in bad[:15]: print('  !', b)
