# -*- coding: utf-8 -*-
"""R48 收口：①HTML 2 篇删模板块 ②全库压多余空行 ③全库重算 wordCount/readingTime"""
import io, json, re, os, sys
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
P = 'data/posts.json'
APPLY = '--apply' in sys.argv
d = json.load(io.open(P, encoding='utf-8'))

H2H = re.compile(r'<h2[^>]*>\s*(.*?)\s*</h2>', re.I | re.S)


def plain(t):
    return re.sub(r'<[^>]+>', '', t).strip().lower()


def html_blocks(c):
    idx = [(m.start(), plain(m.group(1))) for m in H2H.finditer(c)]
    out = []
    for k, (s, t) in enumerate(idx):
        e = idx[k + 1][0] if k + 1 < len(idx) else len(c)
        out.append((t, s, e, c[s:e]))
    return idx, out


DROP_HTML = ['introduction', 'detailed feature analysis', 'performance testing and benchmarks',
             'detailed pricing and value analysis', 'real-world use cases', 'advanced features and hidden capabilities',
             'industry trends and market', 'expert insights and professional perspectives',
             'detailed comparison with leading alternatives', 'future outlook and what to expect']

changed_html = []
for p in d:
    c = p['content']
    if 'rapidly evolving AI landscape' not in c:
        continue
    idx, bs = html_blocks(c)
    if not idx:
        continue
    start = next((s for s, t in idx if t == 'introduction'), None)
    if start is None:
        continue
    end = next((s for s, t in idx if t == 'related articles you might find useful' or t.startswith('conclusion')), len(c))
    cuts = []
    for t, s, e, _ in bs:
        if (start <= s < end) or any(t == x or t.startswith(x) for x in DROP_HTML):
            cuts.append((s, e))
    cuts.sort()
    merged = []
    for s, e in cuts:
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    out, pos = [], 0
    for s, e in merged:
        out.append(c[pos:s])
        pos = e
    out.append(c[pos:])
    newc = re.sub(r'\n{3,}', '\n\n', ''.join(out))
    changed_html.append((p['slug'], len(c), len(newc)))
    if APPLY:
        p['content'] = newc

print('APPLY=%s' % APPLY)
for sl, b, a in changed_html:
    print('  %-36s %7d ->(approx)%7d' % (sl, b, a))

# 全库空行压缩 + 字数重算
gap_fix, wc_fix = 0, 0
for p in d:
    c = p['content']
    c2 = re.sub(r'\n{3,}', '\n\n', c)
    if c2 != c:
        gap_fix += 1
        if APPLY:
            p['content'] = c2
    w = len(re.findall(r"[A-Za-z][A-Za-z'-]*", re.sub(r'<[^>]+>', ' ', c2)))
    old = p.get('wordCount') or 0
    if abs(w - old) > 50:
        wc_fix += 1
        if APPLY:
            p['wordCount'] = w
            p['readingTime'] = '%d min' % max(1, round(w / 200))
print('gap_fixed=%d wordCount_fixed=%d' % (gap_fix, wc_fix))

if APPLY:
    with io.open(P, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    raw = io.open(P, 'rb').read()
    json.loads(raw.decode('utf-8'))
    print('saved bytes=%d bom=%s strict_utf8_ok' % (len(raw), raw.startswith(b'\xef\xbb\xbf')))
