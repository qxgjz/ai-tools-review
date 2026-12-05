# -*- coding: utf-8 -*-
"""2026-12-05 竞品 sitemap 实抓（无代理直连 + 重试 + 原始落盘）
代理 127.0.0.1:7890 不可用（Clash core 未启动，桌面锁定无法 GUI 启停），故改直连并如实记录每次尝试结果。
"""
import os, time, json, requests

P = r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review'
OUT = os.path.join(P, 'iteration_center', 'competitor_sitemap_raw_20261205.json')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'}

targets = {
    'aitoolcrux': 'https://aitoolcrux.com/sitemap.xml',
    'futurepedia': 'https://futurepedia.io/sitemap.xml',
    'topai': 'https://topai.tools/sitemap.xml',
}

s = requests.Session(); s.trust_env = False
result = {}
for name, url in targets.items():
    attempts = []
    text = None
    for i in range(5):
        t0 = time.time()
        try:
            r = s.get(url, headers=UA, timeout=40)
            attempts.append({'try': i + 1, 'status': r.status_code, 'bytes': len(r.content), 'sec': round(time.time() - t0, 1)})
            if r.status_code == 200 and len(r.content) > 1000:
                text = r.text
                break
        except Exception as e:
            attempts.append({'try': i + 1, 'status': 'ERR:' + type(e).__name__, 'sec': round(time.time() - t0, 1)})
        time.sleep(3)
    result[name] = {'url': url, 'ok': text is not None, 'attempts': attempts,
                    'bytes': len(text) if text else 0}
    if text:
        with open(os.path.join(P, 'iteration_center', 'sitemap_%s_20261205.xml' % name), 'w', encoding='utf-8') as f:
            f.write(text)
    print(name, 'OK' if text else 'FAIL', attempts)

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print('saved', OUT)
