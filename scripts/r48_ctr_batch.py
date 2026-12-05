# -*- coding: utf-8 -*-
"""R48 CTR 批量核验：页面级待办对应 title/desc 现状与 SOP 合规"""
import io, json, re, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')

def from_tsx(path):
    src = io.open(path, encoding='utf-8').read()
    m = re.search(r"export const metadata: Metadata = \{(.*?)\n\};", src, re.S)
    if not m:
        return None, None, 'no-metadata-block'
    b = m.group(1)
    t = re.search(r"title:\s*'([^']+)'", b)
    d = re.search(r"description:\s*\n?\s*'([^']+)'", b)
    def unesc(s):
        return s.replace("\\'", "'")
    return (unesc(t.group(1)) if t else None), (unesc(d.group(1)) if d else None), 'ok'

posts = json.load(io.open('data/posts.json', encoding='utf-8'))
P = {p['slug']: p for p in posts}

ROWS = [
    ('CTR-PAGE-RANKING-20261205', '/ranking/', from_tsx('app/ranking/layout.tsx')),
    ('CTR-PAGE-ABOUT-20261027', '/about/', from_tsx('app/about/page.tsx')),
    ('CTR-PAGE-METHODOLOGY-20261205', '/methodology/', from_tsx('app/methodology/page.tsx')),
    ('CTR-PAGE-BEST-AI-CHATBOTS-20261205', '/blog/best-ai-chatbots-2026/',
     ((P.get('best-ai-chatbots-2026') or {}).get('title'), (P.get('best-ai-chatbots-2026') or {}).get('excerpt'), 'posts')),
    ('CTR-PAGE-COPILOT-REVIEW-20261205', '/blog/microsoft-365-copilot-review-2026/',
     ((P.get('microsoft-365-copilot-review-2026') or {}).get('title'), (P.get('microsoft-365-copilot-review-2026') or {}).get('excerpt'), 'posts')),
    ('CTR-PAGE-OPENAI-ASTRA-20261205', '/blog/openai_astra_review/',
     (P['openai_astra_review']['title'], P['openai_astra_review']['excerpt'], 'posts')),
]

print('%-40s %4s %4s %-6s %-6s' % ('todo', 'T', 'D', 'T_ok', 'D_ok'))
bad = []
for tid, url, (t, d, src) in ROWS:
    tl, dl = (len(t) if t else 0), (len(d) if d else 0)
    to, do = 50 <= tl <= 60, 120 <= dl <= 155
    print('%-40s %4d %4d %-6s %-6s' % (tid, tl, dl, to, do))
    print('    T:', t)
    print('    D:', d)
    if not (to and do):
        bad.append((tid, t, d))
print('\nFAIL:', [(x[0]) for x in bad])
