# -*- coding: utf-8 -*-
"""R47 页面级 metadata 优化（/ranking/、/about、/methodology）"""
import io, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')

RANK_T_OLD = 'Best AI Tools Ranking 2026: Top 533 Rated | AIToolCrux'
RANK_T_NEW = 'Best AI Tools Ranking 2026: Top 10 Ranked & Scored'
RANK_D1_OLD = 'Discover the definitive ranking of the best AI tools in 2026. 533+ tools evaluated across 6 dimensions with expert reviews and pricing comparison.'
RANK_D1_NEW = 'Compare 291 AI tools ranked on our 6-dimension score. See the top 10 with prices, free tiers and honest verdicts — updated Dec 2026.'
RANK_D2_OLD = 'Discover the definitive ranking of the best AI tools in 2026. 533+ tools evaluated across 6 dimensions with expert reviews.'
RANK_D2_NEW = 'Compare 291 AI tools on our 6-dimension score. Top 10 with prices, free tiers and verdicts.'
RANK_D3_OLD = 'Discover the definitive ranking of the best AI tools in 2026. 533+ tools evaluated across 6 dimensions.'

ABOUT_T_OLD = 'About AIToolCrux: AI Tools Reviewed & Tested 2026'
ABOUT_T_NEW = 'About AIToolCrux: How We Test 291 AI Tools (2026)'
ABOUT_D_OLD = 'AIToolCrux tests and reviews the best AI tools of 2026. Compare chatbots, image generators, voice tools, and more with real screenshots and pricing.'
ABOUT_D_NEW = 'Meet the team behind 291 hands-on AI tool reviews. See our 6-dimension scoring, real test screenshots, and why 2026 buyers trust our verdicts.'

METH_T_OLD = 'Review Methodology - How We Score AI Tools | AIToolCrux'
METH_T_NEW = 'How We Score AI Tools: Our 6-Dimension Test Method'
METH_D_OLD = 'Learn how AIToolCrux evaluates AI tools with our transparent six-dimensional scoring framework. We test every tool across functionality, UX, pricing, support...'
METH_D_NEW = 'See our transparent scoring: functionality 25%, UX, pricing, integrations, support and ethics. Every AI tool is tested hands-on first.'

JOBS = [
 ('app/ranking/layout.tsx', [(RANK_T_OLD, RANK_T_NEW), (RANK_D1_OLD, RANK_D1_NEW),
                             (RANK_D2_OLD, RANK_D2_NEW), (RANK_D3_OLD, RANK_D2_NEW)]),
 ('app/about/page.tsx', [(ABOUT_T_OLD, ABOUT_T_NEW), (ABOUT_D_OLD, ABOUT_D_NEW)]),
 ('app/methodology/page.tsx', [(METH_T_OLD, METH_T_NEW), (METH_D_OLD, METH_D_NEW)])]

for path, subs in JOBS:
    s = io.open(path, encoding='utf-8').read()
    total = 0
    for old, new in subs:
        c = s.count(old)
        if c:
            s = s.replace(old, new)
            total += c
    io.open(path, 'w', encoding='utf-8', newline='').write(s)
    print('%s: 替换 %d 处' % (path, total))

print('\n长度校验:')
for label, txt in [('ranking title', RANK_T_NEW), ('ranking desc', RANK_D1_NEW),
                   ('about title', ABOUT_T_NEW), ('about desc', ABOUT_D_NEW),
                   ('method title', METH_T_NEW), ('method desc', METH_D_NEW)]:
    print('  %-14s %3d | %s' % (label, len(txt), txt))
