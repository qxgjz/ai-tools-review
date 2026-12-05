# -*- coding: utf-8 -*-
"""竞品分类 vs 本站分类/博客覆盖 缺口比对（数据全部来自 20261205 实抓文件）"""
import re, json, os, glob

P = r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review'
IC = os.path.join(P, 'iteration_center')

# 1) 本站覆盖面
t = open(os.path.join(IC, 'sitemap_aitoolcrux_20261205.xml'), encoding='utf-8').read()
locs = [u.replace('https://www.aitoolcrux.com', '').replace('https://aitoolcrux.com', '')
        for u in re.findall(r'<loc>(.*?)</loc>', t)]
own_cat = sorted({u.split('/')[2] for u in locs if u.startswith('/category/') and len(u.split('/')) > 2})
own_sub = sorted({u.split('/')[2] for u in locs if u.startswith('/subcategory/') and len(u.split('/')) > 2})
blog_slugs = sorted({u.strip('/').split('/')[-1] for u in locs if u.startswith('/blog/') and u.strip('/').count('/') >= 1})

# 2) 竞品分类
cats = json.load(open(os.path.join(IC, 'competitor_categories_20261205.json'), encoding='utf-8'))
fp = set(cats['futurepedia_categories']['cats']) - {'3'}
top = set(cats['topai_home']['cats'])

def norm(s):
    return s.replace('-', ' ')

# 3) 覆盖判定：分类名 token 是否出现在本站 category/subcategory 或 blog slug
def cover(cat):
    words = [w for w in cat.split('-') if len(w) > 2]
    core = words[-1] if words else cat
    hit_cat = cat in own_cat or cat in own_sub
    stems = {core, core[:-1] if core.endswith('s') else core + 's'}
    hit_blog = [s for s in blog_slugs if any(st in s for st in stems)]
    return hit_cat, hit_blog

rows = []
for src, pool in (('futurepedia', fp), ('topai', top)):
    for c in sorted(pool):
        hit_cat, hit_blog = cover(c)
        rows.append({'source': src, 'category': c, 'own_category': hit_cat,
                     'blog_hits': len(hit_blog), 'blog_sample': hit_blog[:3],
                     'gap': (not hit_cat) and len(hit_blog) == 0})

out = {'own': {'categories': own_cat, 'subcategories': own_sub, 'blog_count': len(blog_slugs),
               'total_sitemap_urls': len(locs)},
       'competitor': {'futurepedia_cats': len(fp), 'topai_cats': len(top)},
       'rows': rows}
json.dump(out, open(os.path.join(IC, 'competitor_gap_20261205.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)

print('own categories', len(own_cat), own_cat)
print('own subcategories', len(own_sub), own_sub[:12])
print('own blog', len(blog_slugs), 'sitemap', len(locs))
print('fp cats', len(fp), 'topai cats', len(top))
gaps = [r for r in rows if r['gap']]
print('GAP rows', len(gaps))
for r in gaps:
    print('  GAP', r['source'], r['category'])
weak = [r for r in rows if not r['gap'] and not r['own_category'] and r['blog_hits'] <= 1]
print('weak coverage', len(weak), [(r['source'], r['category'], r['blog_hits']) for r in weak[:10]])
