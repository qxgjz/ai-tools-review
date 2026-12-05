import json, io, datetime

STATE = "iteration_center/state.json"
LOG = "iteration_center/window_logs/polisher_2026-12-05.md"
COMMIT = "4df6cbb"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S+08:00")

with io.open(STATE, "r", encoding="utf-8") as f:
    s = json.load(f)

done = s.setdefault("completed_todo", [])
print("sample keys:", sorted((done[-1] if done else {}).keys()))

rid = "POLISH-R47-20261205"
if not any(t.get("id") == rid for t in done):
    done.append({
        "id": rid,
        "title": "打磨师 R47：posts.json BOM 修复 + 107 title/234 excerpt 改写 + 3 篇低分 63->100 + ranking/about/methodology metadata 重写",
        "priority": "P0",
        "assignee": "窗口5",
        "status": "completed",
        "date": "2026-12-05",
        "completed_at": NOW,
        "commit": COMMIT,
        "evidence": {
            "posts_total": 291,
            "meta_check_abnormal": 0,
            "zens_low_under_70": 0,
            "tsc": "exit 0",
            "junk_cleaned_articles": 52,
            "flesch_note": "3 篇修复文章 Flesch 21.0/30.7/22.5 未达 50，已如实记录",
            "open_p0": "P0-CONTENT-TEMPLATE-EXPANSION-20261205",
        },
    })
    print("appended:", rid)
else:
    print("exists, skip:", rid)

s["last_run"] = NOW
s["current_round"] = max(int(s.get("current_round") or 0), 80)

with io.open(STATE, "w", encoding="utf-8", newline="\n") as f:
    json.dump(s, f, ensure_ascii=False, indent=2)
    f.write("\n")

with io.open(STATE, "r", encoding="utf-8") as f:
    s2 = json.load(f)
assert s2["current_round"] >= 80
print("state ok: round=%s last_run=%s completed=%d pending_win5=%d" % (
    s2["current_round"], s2["last_run"], len(s2["completed_todo"]),
    sum(1 for t in s2.get("current_todo", []) if t.get("status") == "pending" and "窗口5" in str(t.get("assignee")))))

SECTION = u"""
## 8. 提交与推送

| 项 | 值 |
|---|---|
| commit | `%s`（父 `62a1a5e`） |
| 推送结果 | `62a1a5e..%s  main -> main`，`git ls-remote` 对账一致 |
| 提交范围 | posts.json、3 个页面 metadata、state.json、本日志、22 个 r47_*.py 脚本；未纳入其他窗口的 M 文件与未跟踪临时文件 |
| 通道变化（如实记录） | 原定走 `127.0.0.1:7890` 代理失败：Clash 内核未运行（仅 MyClashHelperService 在跑），启动 `MyClash.exe` + `MyClashCore.exe` 后 7890 仍未监听。实测直连 `api.github.com` / `github.com` 均返回 200，遂清空 `HTTP(S)_PROXY` 并用 `git -c "http.proxy=" -c "https.proxy="` 直连 push 成功 |

### 本轮遗留（未假完成）

| 项 | 状态 |
|---|---|
| `P0-CONTENT-TEMPLATE-EXPANSION-20261205` | pending，33 篇 60k+ 字符正文的 AI 套话段未删（与 FAQ/Final Verdict/Conclusion/Related Reading 交错，需按 H2 白名单逐篇处理） |
| 3 篇修复文章可读性 | Flesch 21.0 / 30.7 / 22.5，均 <50，未达标 |
| `CTR-PAGE-HOMEPAGE-20261102` | 首页 metadata 未改（root layout 全站共用，需 page 级 metadata） |
""" % (COMMIT, COMMIT)

with io.open(LOG, "a", encoding="utf-8", newline="\n") as f:
    f.write(SECTION)

print("log appended")
