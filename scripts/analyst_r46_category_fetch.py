# -*- coding: utf-8 -*-
"""竞品分类页直抓（sitemap 已失效/变浅），从 HTML 提取 /ai-tools/<cat> 分类集合"""
import re, time, json, os, requests

P = r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review'
s = requests.Session(); s.trust_env = False
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0.0.0 Safari/537.36',
      'Accept-Language': 'en-US,en;q=0.9'}

PAGES = {
    'futurepedia_categories': 'https://www.futurepedia.io/ai-tools',
    'futurepedia_home': 'https://www.futurepedia.io/',
    'topai_home': 'https://topai.tools/',
}

def get(url, tries=4):
    for i in range(tries):
        try:
            r = s.get(url, headers=UA, timeout=45)
            if r.status_code == 200:
                return 200, r.text
            code = r.status_code
        except Exception as e:
            code = 'ERR:' + type(e).__name__
        time.sleep(3)
    return code, ''

out = {}
for k, u in PAGES.items():
    code, html = get(u)
    cats = set()
    if html:
        # futurepedia: /ai-tools/<cat>    topai: /category/<cat> or /tool/<x>
        cats |= set(re.findall(r'href=["\'](?:https://www\.futurepedia\.io)?/ai-tools/([a-z0-9\-]+)', html))
        cats |= set(re.findall(r'href=["\'](?:https://topai\.tools)?/category/([a-z0-9\-]+)', html))
        cats |= set(re.findall(r'href=["\'](?:https://topai\.tools)?/tool/([a-z0-9\-]+)', html) and [])
        with open(os.path.join(P, 'iteration_center', 'html_%s_20261205.html' % k), 'w', encoding='utf-8') as f:
            f.write(html)
    out[k] = {'url': u, 'status': code, 'bytes': len(html), 'n_cats': len(cats), 'cats': sorted(cats)}
    print(k, code, len(html), 'cats=', len(cats))
    if cats:
        print('  sample:', sorted(cats)[:12])

with open(os.path.join(P, 'iteration_center', 'competitor_categories_20261205.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print('saved competitor_categories_20261205.json')
