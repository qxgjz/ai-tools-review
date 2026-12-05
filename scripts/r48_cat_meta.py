# -*- utf-8 -*-
"""R48 分类页 title/desc 模板实算：长度分布 + 语法冗余 + 超限清单"""
import io, json, re, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
src = io.open('app/category/[slug]/page.tsx', encoding='utf-8').read()
idx = src.find('const CATEGORIES')
seg = src[idx:idx + 6000]
names = dict(re.findall(r"(\w+):\s*\{\s*\n\s*name:\s*'([^']+)'", seg))
tools = json.load(io.open('data/tools-index.json', encoding='utf-8'))
cnt = {}
for t in tools:
    c = t.get('category')
    if c:
        cnt[c] = cnt.get(c, 0) + 1

print('CATEGORIES parsed:', len(names))
print('%-14s %5s %3s %5s %6s %6s' % ('slug', 'tools', 'T', 'D', 'T_ok', 'D_ok'))
badT, badD, rows = [], [], []
for slug, name in names.items():
    n = cnt.get(slug, 0)
    cat = re.sub(r'^AI\s+', '', name); cat = re.sub(r'^AI', '', cat)
    title = 'Best %s AI Tools: Top %d Rated | AIToolCrux' % (cat, n)
    desc = ('Discover the best %s AI tools in 2026. Expert reviews with 6-dimension ratings, pricing comparison, '
            'pros and cons. Top picks: A, B, C. Find the perfect %s tool for your needs.') % (cat, cat)
    desc = desc[:160]
    rows.append((slug, n, len(title), len(desc), title))
    if not (50 <= len(title) <= 60): badT.append((slug, len(title), title))
    if not (120 <= len(desc) <= 155): badD.append((slug, len(desc)))
print('T out of 50-60: %d' % len(badT))
for s, l, t in badT[:12]:
    print('   %-14s %3d  %s' % (s, l, t))
print('D out of 120-155: %d (all 160-truncated=%s)' % (len(badD), len(badD) == len(names)))
print('T range: %d-%d | D fixed=160' % (min(r[2] for r in rows), max(r[2] for r in rows)))
print('\n语法冗余检查（含 "AI Tools: Top" 且 category 已含 AI 语义）:')
for s, n, tl, dl, t in rows[:8]:
    print('   %-14s %s' % (s, t))
