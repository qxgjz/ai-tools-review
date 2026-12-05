# -*- utf-8 -*-
"""R48 新模板模拟：验证 category(14) + subcategory(69) 的 title 50-60 / desc 120-155"""
import io, json, re, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
src = io.open('app/category/[slug]/page.tsx', encoding='utf-8').read()
seg = src[src.find('const CATEGORIES'): src.find('const CATEGORIES') + 6000]
names = dict(re.findall(r"(\w+):\s*\{\s*\n\s*name:\s*'([^']+)'", seg))
tools = json.load(io.open('data/tools-index.json', encoding='utf-8'))
bycat = {}
for t in tools:
    bycat.setdefault(t.get('category'), []).append(t.get('name', ''))
sc = json.load(io.open('data/subcategories.json', encoding='utf-8'))

def pick(cands):
    r = next((t for t in cands if 50 <= len(t) <= 60), None)
    if r: return r
    return sorted(cands, key=lambda t: abs(len(t) - 55))[0]

def desc_cat(cat, top):
    base = 'Best %s AI tools in 2026, tested hands-on across 6 criteria. Compare pricing, free tiers and verdicts.' % cat
    full = base + ' Top picks: %s.' % top
    if len(full) <= 155: d = full
    elif len(base) >= 120: d = base
    else: d = base + ' Updated monthly.'
    return d[:155]

print('=== CATEGORY (n=%d) ===' % len(names))
bad = []
for slug, name in names.items():
    cat = re.sub(r'^AI\s+', '', name); cat = re.sub(r'^AI', '', cat)
    n = len(bycat.get(slug, []))
    top = ', '.join(sorted(bycat.get(slug, []), key=len, reverse=True)[:3])
    tb = 'Best %s AI Tools 2026: Top %d Rated' % (cat, n)
    t = pick([tb + ', Hands-On Tested', tb + ' & Tested', tb,
              'Best %s AI Tools 2026: %d Ranked & Tested' % (cat, n),
              'Best %s AI Tools 2026: Comparative Reviews' % cat])
    d = desc_cat(cat, top)
    ok = 50 <= len(t) <= 60 and 120 <= len(d) <= 155
    if not ok: bad.append((slug, len(t), len(d)))
    print('%-13s n=%-3d T=%-2d D=%-3d %s' % (slug, n, len(t), len(d), 'OK' if ok else 'FAIL'))
    print('    %s' % t)

print('CATEGORY FAIL: %d' % len(bad))

print('\n=== SUBCATEGORY (n=%d) ===' % len(sc))
bad2 = []
seen = {}
for k, v in sc.items():
    nm = v.get('name', '')
    seen[nm] = seen.get(nm, 0) + 1
for k, v in sc.items():
    nm = v['name']; bare = re.sub(r'^AI\s+', '', nm, flags=re.I)
    parent = v.get('parent', '')
    lead = bare
    if seen.get(nm, 0) > 1:
        lead = '%s (%s)' % (bare, re.sub(r'^AI\s+', '', parent, flags=re.I))
    n = v.get('toolCount') or 0
    noun = '' if re.search(r'tools?$', bare, re.I) else ' Tools'
    if n > 0:
        c = ['Best %s%s 2026: Top %d Rated, Hands-On Tested' % (lead, noun, n),
             'Best %s%s 2026: Top %d Rated & Tested' % (lead, noun, n),
             '%s%s 2026: %d Tested & Ranked' % (lead, noun, n),
             'Best %s%s 2026: Ranked & Tested' % (lead, noun),
             'Best %s%s 2026: Hands-On Reviews' % (lead, noun)]
    else:
        c = ['Best %s%s 2026: Ranked, Priced, Hands-On Tested' % (lead, noun),
             'Best %s%s 2026: Ranked, Priced & Tested' % (lead, noun),
             'Best %s%s 2026: Hands-On Reviews' % (lead, noun),
             '%s%s 2026: Buying Guide & Comparisons' % (lead, noun),
             'Best %s%s 2026' % (lead, noun)]
    t = pick(c)
    d = 'Compare %s tools for 2026: 6-criteria scores, real hands-on tests, pricing, pros and cons, plus clear verdicts.' % bare.lower()
    if len(d) < 120: d += ' Updated with new test data.'
    d = d[:155]
    ok = 50 <= len(t) <= 60 and 120 <= len(d) <= 155
    if not ok: bad2.append((k, len(t), len(d), t))
print('SUBCATEGORY FAIL: %d / %d' % (len(bad2), len(sc)))
for b in bad2[:15]: print('   %-22s T=%-2d D=%-3d  %s' % b)
print('\nTOTAL FAIL: %d' % (len(bad) + len(bad2)))
