# -*- coding: utf-8 -*-
"""修 3 篇插入 bullet 的截断破损（用 keyTakeaways 原文回填）"""
import io, json, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
S = ['how-to-use-ai-for-research-paper-2026', 'how-to-use-ai-for-small-business-2026', 'best-ai-detection-tools-2026']
BAD = {'free', 'and', 'the', 'to', 'for', 'with', 'of', 'a', 'an', 'in', 'or', 'is', 'that', 'which', 'your', 'its'}
d = json.load(io.open('data/posts.json', encoding='utf-8'))
for p in d:
    if p['slug'] not in S: continue
    c = p['content']
    kt = [re.sub(r'\*\*', '', x).strip() for x in (p.get('keyTakeaways') or [])]
    lines = c.split('\n')
    out = []
    bi = 0
    for ln in lines:
        if ln.startswith('- ') and bi < len(kt):
            body = ln[2:].rstrip()
            last = body.split()[-1].lower().strip('.,;:!?') if body.split() else ''
            full = kt[bi]
            if last in BAD and not body.rstrip('.').endswith(full.rstrip('.')):
                out.append('- ' + full)
            else:
                out.append(ln)
            bi += 1
        else:
            out.append(ln)
    p['content'] = '\n'.join(out)
io.open('data/posts.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=2))

for p in d:
    if p['slug'] not in S: continue
    print('===', p['slug'])
    i = p['content'].find('<!-- r47-tldr-faq')
    seg = p['content'][i:i + 900]
    for ln in seg.split('\n'):
        if ln.startswith('- ') or ln.startswith('**TL;DR'):
            print('  ', ln[:200])
    break
