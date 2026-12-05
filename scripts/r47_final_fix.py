# -*- coding: utf-8 -*-
"""R47 末轮：剥 excerpt 开头 Quick Answer 前缀 + 修 2 条悬空尾句"""
import io, json, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))

MANUAL = {
 'best-ai-fun-tools-2026': 'instant gifting',
}
fixed = []
for p in d:
    e = p['excerpt']
    e2 = re.sub(r'(Quick\s*Answer|Meta\s*Description)\s*[:\-—]\s*', '', e, flags=re.I).strip()
    e2 = re.sub(r'^(Quick\s*Answer|Answer)\s*', '', e2, flags=re.I).strip()
    if p['slug'] == 'best-ai-tools-for-beginners-2026':
        idx = e2.rfind('. ', 0, len(e2) - 1)
        if idx >= 100:
            e2 = e2[:idx + 1]
    if p['slug'] == 'best-ai-fun-tools-2026':
        e2 = re.sub(r'\bfor instant\.$', 'for instant gifting.', e2)
        if len(e2) > 155:
            e2 = e2[:e2.rfind('. ')].strip()
    if e2 != e:
        fixed.append((p['slug'], len(e), len(e2), e2))
    p['excerpt'] = e2

io.open('data/posts.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=2))
print('fixed', len(fixed))
for sl, n0, n1, e2 in fixed:
    print('  [%d->%d] %s :: %s' % (n0, n1, sl, e2[:90]))
