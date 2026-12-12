# -*- coding: utf-8 -*-
"""r50 competitor + own sitemap fetch. Real HTTP only; failures recorded, never invented."""
import io, json, re, datetime, collections
import requests

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
      'Accept-Language': 'en-US,en;q=0.9'}
OUT = 'iteration_center/competitor_categories_20261212.json'
res = {'fetched_at': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
       'sources': {}, 'own': {}, 'gaps': []}

# 1 own sitemap
try:
    r = requests.get('https://www.aitoolcrux.com/sitemap.xml', headers=UA, timeout=40)
    locs = re.findall(r'<loc>(.*?)</loc>', r.text)
    buckets = collections.Counter()
    cats = []
    for u in locs:
        p = u.replace('https://www.aitoolcrux.com', '').strip('/')
        seg = p.split('/')[0] if p else 'home'
        buckets[seg] += 1
        if seg == 'category':
            cats.append(p.split('/')[1] if len(p.split('/')) > 1 else '')
        elif seg == 'subcategory':
            cats.append(p.split('/')[1] if len(p.split('/')) > 1 else '')
    res['own'] = {'status': r.status_code, 'bytes': len(r.content), 'url_count': len(locs),
                  'buckets': dict(buckets), 'category_urls': sorted(set(cats)), 'category_count': len(set(cats))}
    print('own sitemap', r.status_code, len(r.content), len(locs), dict(buckets))
except Exception as e:
    res['own'] = {'error': repr(e)}
    print('own sitemap ERROR', repr(e))

# 2 futurepedia
for name, url, pat in [('futurepedia', 'https://futurepedia.io/ai-tools', r'/ai-tools/([a-z0-9\-]+)'),
                       ('topai', 'https://topai.tools', r'/(?:category|ai-tools)/([a-z0-9\-]+)')]:
    try:
        r = requests.get(url, headers=UA, timeout=45)
        slugs = sorted(set(re.findall(pat, r.text)))
        # drop obvious non-category tokens
        slugs = [s for s in slugs if len(s) > 2 and s not in ('submit', 'about', 'pricing', 'blog')]
        res['sources'][name] = {'url': url, 'status': r.status_code, 'bytes': len(r.content),
                                'categories': slugs, 'count': len(slugs)}
        print(name, r.status_code, len(r.content), len(slugs))
    except Exception as e:
        res['sources'][name] = {'url': url, 'error': repr(e)}
        print(name, 'ERROR', repr(e))

# 3 gaps vs own categories + subcategories
subs = json.load(io.open('data/subcategories.json', encoding='utf-8-sig'))
own = set(res['own'].get('category_urls') or []) | set(subs.keys())
def norm(s):
    s = s.lower()
    for w in ('ai-', '-ai', 'ai', 'tools', 'tool', 'generators', 'generator'):
        s = s.replace(w, '')
    return re.sub(r'[^a-z0-9]', '', s)
own_n = {norm(x) for x in own}
gaps = []
for src in ('futurepedia', 'topai'):
    for c in (res['sources'].get(src, {}) or {}).get('categories', []):
        if norm(c) and norm(c) not in own_n:
            gaps.append({'source': src, 'competitor_category': c})
res['gaps'] = gaps
res['gap_count'] = len(gaps)
json.dump(res, io.open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('gap rows', len(gaps), '->', OUT)
print('sample gaps', [g['competitor_category'] for g in gaps[:40]])
