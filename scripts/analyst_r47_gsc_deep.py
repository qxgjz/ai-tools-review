#!/usr/bin/env python3
"""r47: deep GSC pull (all queries/pages, rowLimit 5000) + opportunity analysis.

Proxy is now alive (127.0.0.1:7890). Output: iteration_center/gsc_deep_20261205.json
No fabrication: every number comes from the API response.
"""
import json
import os
import time
from datetime import datetime, timedelta, timezone

import jwt
import requests

SITE_URL = "sc-domain:aitoolcrux.com"
SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]
PROXY = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
CRED = r"C:\Users\通明街\Downloads\aitoolcrux-automation-2f297efa91fb.json"
OUT = os.path.join("iteration_center", "gsc_deep_20261205.json")


def get_token():
    cred = json.load(open(CRED, encoding="utf-8"))
    now = int(time.time())
    payload = {
        "iss": cred["client_email"],
        "scope": " ".join(SCOPES),
        "aud": "https://oauth2.googleapis.com/token",
        "iat": now,
        "exp": now + 3600,
    }
    assertion = jwt.encode(payload, cred["private_key"], algorithm="RS256")
    r = requests.post(
        "https://oauth2.googleapis.com/token",
        data={"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": assertion},
        proxies=PROXY,
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["access_token"]


def query(token, dims, start, end, limit=5000):
    body = {
        "startDate": start,
        "endDate": end,
        "dimensions": dims,
        "rowLimit": limit,
        "type": "web",
    }
    r = requests.post(
        "https://www.googleapis.com/webmasters/v3/sites/" + SITE_URL + "/searchAnalytics/query",
        headers={"Authorization": "Bearer " + token},
        json=body,
        proxies=PROXY,
        timeout=60,
    )
    if r.status_code != 200:
        return {"error": r.status_code, "body": r.text[:400]}
    return r.json()


def main():
    token = get_token()
    end = datetime.now(timezone.utc).date() - timedelta(days=2)
    start = end - timedelta(days=29)
    end_s, start_s = end.isoformat(), start.isoformat()
    print("window", start_s, "->", end_s)

    q_all = query(token, ["query"], start_s, end_s)
    p_all = query(token, ["page"], start_s, end_s)
    pq_all = query(token, ["query", "page"], start_s, end_s)
    d_all = query(token, ["date"], start_s, end_s)

    q_rows = q_all.get("rows", [])
    p_rows = p_all.get("rows", [])
    pq_rows = pq_all.get("rows", [])

    def rows(lst):
        return [
            {
                "key": " | ".join(r["keys"]),
                "clicks": r["clicks"],
                "impressions": r["impressions"],
                "ctr": round(r["ctr"] * 100, 2),
                "position": round(r["position"], 1),
            }
            for r in lst
        ]

    data = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "window": {"start": start_s, "end": end_s},
        "errors": {
            "query": q_all.get("error"),
            "page": p_all.get("error"),
            "query_page": pq_all.get("error"),
            "date": d_all.get("error"),
        },
        "query_count": len(q_rows),
        "page_count": len(p_rows),
        "query_page_count": len(pq_rows),
        "queries": rows(q_rows),
        "pages": rows(p_rows),
        "query_pages": rows(pq_rows),
        "daily": rows(d_all.get("rows", [])),
    }

    # Easy wins: position 15-50, impressions >= 1
    data["easy_wins_queries"] = [x for x in data["queries"] if 15 <= x["position"] <= 50 and x["impressions"] >= 1]
    data["easy_wins_pages"] = [x for x in data["pages"] if 15 <= x["position"] <= 50 and x["impressions"] >= 1]
    # CTR candidates: pos 5-15, ctr < 3%
    data["ctr_candidates_pages"] = [x for x in data["pages"] if 5 <= x["position"] <= 15 and x["ctr"] < 3]
    data["ctr_candidates_queries"] = [x for x in data["queries"] if 5 <= x["position"] <= 15 and x["ctr"] < 3]
    # CTR fallback 5-20
    data["ctr_candidates_pages_5_20"] = [x for x in data["pages"] if 5 <= x["position"] <= 20 and x["ctr"] < 3]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    print("queries", len(q_rows), "pages", len(p_rows), "query_page", len(pq_rows))
    print("easy_wins queries", len(data["easy_wins_queries"]), "pages", len(data["easy_wins_pages"]))
    print("ctr cand pages", len(data["ctr_candidates_pages"]), "5-20", len(data["ctr_candidates_pages_5_20"]))
    print("saved", OUT)


if __name__ == "__main__":
    main()
