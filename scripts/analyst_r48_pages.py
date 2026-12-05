#!/usr/bin/env python3
"""r48: fetch on-page SEO facts for the pages GSC says rank but never get clicks.

Read-only. Writes iteration_center/onpage_audit_20261205.json
"""
import json
import re
import os
import time

import requests

PROXY = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
PATHS = [
    "/ranking/",
    "/blog/best-ai-chatbots-2026/",
    "/blog/microsoft-365-copilot-review-2026/",
    "/methodology/",
    "/blog/openai_astra_review/",
    "/blog/gemini_38_flash_review",
    "/category/agent-runtime/",
    "/tools/elia/",
    "/",
    "/about",
    "/about/",
]
BASE = "https://www.aitoolcrux.com"
OUT = os.path.join("iteration_center", "onpage_audit_20261205.json")


def grab(url):
    t = time.time()
    r = None
    last_err = None
    for px in (None, PROXY):
        try:
            r = requests.get(url, proxies=px, timeout=25, allow_redirects=True,
                             headers={"User-Agent": "Mozilla/5.0 (compatible; AnalystBot/1.0)"})
            break
        except Exception as e:
            last_err = type(e).__name__ + ": " + str(e)[:120]
    if r is None:
        return {"url": url, "error": last_err, "sec": round(time.time() - t, 1)}
    html = r.text or ""
    def m(pat):
        mm = re.search(pat, html, re.I | re.S)
        return re.sub(r"\s+", " ", mm.group(1)).strip()[:220] if mm else None
    title = m(r"<title[^>]*>(.*?)</title>")
    desc = m(r'<meta[^>]+name="description"[^>]+content="([^"]*)"')
    if desc is None:
        desc = m(r'<meta[^>]+content="([^"]*)"[^>]+name="description"')
    canon = m(r'<link[^>]+rel="canonical"[^>]+href="([^"]*)"')
    if canon is None:
        canon = m(r'<link[^>]+href="([^"]*)"[^>]+rel="canonical"')
    robots = m(r'<meta[^>]+name="robots"[^>]+content="([^"]*)"')
    h1 = m(r"<h1[^>]*>(.*?)</h1>")
    h1 = re.sub(r"<[^>]+>", "", h1) if h1 else None
    return {
        "url": url,
        "final_url": r.url,
        "status": r.status_code,
        "sec": round(time.time() - t, 1),
        "title": title,
        "title_len": len(title) if title else None,
        "description": desc,
        "desc_len": len(desc) if desc else None,
        "canonical": canon,
        "robots": robots,
        "h1": h1,
    }


rows = []
for p in PATHS:
    rows.append(grab(BASE + p))
    print(rows[-1]["url"], rows[-1].get("status"), rows[-1].get("title_len"), rows[-1].get("desc_len"))

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": rows},
              f, ensure_ascii=False, indent=1)
print("saved", OUT)
