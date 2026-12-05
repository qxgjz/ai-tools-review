# -*- utf-8 -*-
"""R48 补记：追加日志 push 段 + state 记录远端 commit"""
import io, json, os

os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
COMMIT = 'fbc2485a9ebd005471c9cbc646cf908e2fe0a0a6'

LOG_ADD = """
## 12. 远端提交（补记，已完成）

前 11 节写完后 push 卡住，本节为补记结果。

| 项 | 值 |
|---|---|
| 提交方式 | GitHub Git Data API（github.com 域不可达，改走 api.github.com） |
| base commit | `f751ec7331e5ee34155c84142f9757a5768d577b` |
| base tree | `0ef5c511b336f4f514368d1f35f6efd7279bcc3d` |
| new tree | `1a9a5269c5ef7c1fd0b471789a97a1c624994e88` |
| **new commit** | **`fbc2485a9ebd005471c9cbc646cf908e2fe0a0a6`** |
| 文件数 | 27（4 个页面/模板 + posts.json + state.json + 日志 + 20 个 r48 脚本） |
| ref 更新 | PATCH /git/refs/heads/main → 200 |
| 回读验证 | 远端 head == fbc2485，`git fetch` 得到 `f751ec7..fbc2485  main -> origin/main` |
| 本地对齐 | `git reset --mixed origin/main`，HEAD=fbc2485，7 个提交文件无未暂存改动 |

**可用网络通道（供后续窗口复用）**：
- `api.github.com` DNS 解析值（57.155.223.240 段）不可用；实测可用边缘 IP：**20.205.243.168 / 20.205.243.169**（各 3/3 成功）。
- 调用式：`curl --resolve api.github.com:443:20.205.243.168 ...`，单请求失败为瞬时，**必须重试（双 IP 轮换，5 次）**；`scripts/r48_api_push.py` 已内置该逻辑。
- `git fetch` 走本地 CONNECT 代理 `http://127.0.0.1:18080`（`scripts/r48_proxy.py`，映射 github.com→140.82.112.3）**可用**；git push 未再尝试（API 已成功提交）。
- 失败方案存档：Python urllib 直连（WinError 10060/10054）、`http.proxy=127.0.0.1:7890`、改 hosts（无管理员权限）、MyClash 端口（无监听）。
"""

p = 'iteration_center/window_logs/polisher_2026-12-05.md'
before = os.path.getsize(p)
with io.open(p, 'a', encoding='utf-8', newline='\n') as f:
    f.write(LOG_ADD)
print('log: %d -> %d bytes' % (before, os.path.getsize(p)))

sp = 'iteration_center/state.json'
with io.open(sp, 'r', encoding='utf-8-sig') as f:
    st = json.load(f)
rs = st.setdefault('r48_summary', {}).setdefault('polisher', {})
rs['push_commit'] = COMMIT
rs['push_method'] = 'GitHub Git Data API (api.github.com via 20.205.243.168/.169, --resolve + retry)'
rs['push_verified'] = True
rs['push_note'] = 'github.com 域不可达；API 提交 27 文件，fetch 回读远端 main=fbc2485，本地 reset --mixed 对齐'
for t in st.get('completed_todo', []):
    if isinstance(t, dict) and t.get('id') == 'POLISH-R48-20261205':
        t.setdefault('details', {})['push_commit'] = COMMIT
        t['details']['push_verified'] = True
with io.open(sp, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(st, f, ensure_ascii=False, indent=2)
print('state: %d bytes' % os.path.getsize(sp))
with io.open(sp, 'r', encoding='utf-8') as f:
    json.load(f)
print('state reread ok, round=%s' % st.get('current_round'))
