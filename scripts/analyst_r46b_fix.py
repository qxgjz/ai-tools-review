# -*- coding: utf-8 -*-
"""r46b: 修正 GSC/GA4 状态（GA4 已由另一窗口拉取到 12-03），并落 GA4 渠道异常发现"""
import json, os
from datetime import datetime

P = r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review'
IC = os.path.join(P, 'iteration_center')
TS = datetime.now().isoformat(timespec='seconds')

addendum = """

## r46b（2026-12-05 · 状态修正：GA4 已到位，GSC 仍断供）

> 触发原因：推送时发现远端已有另一窗口提交 `a75efa1 📈 GA4 data 2026-12-05`，含 27 个 `ga4_*.md`（覆盖至 2026-12-03）。原 r46 段"GA4 无法拉取"的判断需修正——**GA4 已由他人落盘，GSC 仍未更新**。

### A. 数据现状修正
| 数据源 | 状态 | 证据 |
|---|---|---|
| GA4 | **已到位** | `gsc-ga4-report/ga4_2026-11-06_2026-12-03.md`，Generated 2026-12-05T01:05Z，Period 2026-11-06~12-03 |
| GSC | **仍断供** | 无 11-01 之后窗口文件；最新仍是 `2026-10-02_2026-10-31.md` |

### B. GA4 实读结果（2026-11-06 ~ 2026-12-03）

| 指标 | 数值 |
|---|---|
| Sessions | 4,808 |
| Total Users | 4,596 |
| Engaged Sessions | 303 |
| Engagement Rate | **6.3%** |
| Avg Session Duration | **12.0s** |
| Screen Page Views | 3,685 |
| Key Events | 0 |

**渠道结构（关键异常）**

| Channel | Sessions | 占比 | Engaged |
|---|---|---|---|
| Direct | 4,744 | **98.7%** | 286 |
| Unassigned | 47 | 1.0% | 0 |
| Organic Search | **11** | **0.2%** | 8 |
| AI Assistant | 10 | 0.2% | 3 |
| Referral | 6 | 0.1% | 6 |

**落地页异常**
- `(not set)`：1,589 sessions，engaged 仅 1（0.1%）——典型无落地页/机器人请求特征。
- `/submit`：241 sessions，engaged 148（**61.4%**）——为全站唯一高互动页（提交工具表单的真实用户）。
- `/api/og`：23 sessions（API 端点被计入会话，说明 GA4 过滤不足）。

### C. 判定与影响（P0 级）
1. **自然搜索近乎归零**：Organic Search 30 天仅 11 sessions，与 GSC 曝光断崖（10-31 后连续 <5/天）互相印证——SEO 侧未恢复，不是统计延迟问题。
2. **流量主体是机器流量**：Direct 98.7% + `(not set)` 1,589 次 + 12s 平均时长 + 0 转化，判断为爬虫/监控/预取流量。任何"流量涨跌"结论在清洗前都不可信。
3. **商业价值近似 0**：0 key events、engaged 303（6.3%），其中真实高意图仅 `/submit` 的 148。
4. **与 r45 结论一致但更严重**：r45 判断"曝光断崖未恢复"，GA4 现给出对应证据（organic 11 sessions）。

### D. 行动（写入 state.json）
- 新增 `P0-GA4-CHANNEL-BOT-20261205`：清洗 GA4 机器人/内网流量并核查 Cloudflare UA 分布，确认真实自然流量基线。
"""
af = os.path.join(IC, 'audit_findings.md')
s = open(af, encoding='utf-8').read()
if 'r46b（2026-12-05' not in s:
    open(af, 'a', encoding='utf-8').write(addendum)
    print('audit addendum written')

# latest_report 补 GA4 说明
lr = os.path.join(P, 'gsc-ga4-report', 'latest_report.md')
s2 = open(lr, encoding='utf-8').read()
if 'GA4 已到位（r46b 修正）' not in s2:
    open(lr, 'a', encoding='utf-8').write("""

## GA4 已到位（r46b 修正）

- `ga4_2026-11-06_2026-12-03.md`（2026-12-05 生成）：4,808 sessions / 4,596 users / engaged 303（6.3%）/ 12.0s / 0 key events。
- 渠道：Direct 4,744（98.7%）、Organic Search **11**、AI Assistant 10、Referral 6；`(not set)` 落地 1,589 sessions（engagement 0.1%），`/submit` 241（61.4%）。
- 结论：自然搜索近乎归零 + 主体为机器流量；GSC 仍停在 10-31。
""")
    print('latest_report note written')

# state.json
sp = os.path.join(IC, 'state.json')
d = json.load(open(sp, encoding='utf-8-sig'))
nf = d['next_iteration_focus']
ids = {t.get('id') for t in nf}

d['last_ga4_pull'] = '2026-12-05'
d['last_ga4_sessions'] = '4808'
d['last_ga4_engagement_rate'] = 6.3
d['last_gsc_pull'] = d.get('last_gsc_pull')  # 不伪造
d['ga4_channel_audit_20261205'] = {
    'period': '2026-11-06~2026-12-03', 'sessions': 4808, 'users': 4596, 'engaged': 303,
    'engagement_rate_pct': 6.3, 'avg_session_sec': 12.0, 'key_events': 0,
    'direct_pct': 98.7, 'organic_search_sessions': 11, 'ai_assistant_sessions': 10, 'referral_sessions': 6,
    'not_set_landing_sessions': 1589, 'submit_sessions': 241, 'submit_engagement_pct': 61.4,
    'verdict': 'machine-traffic-dominant; organic search near zero',
    'source_file': 'gsc-ga4-report/ga4_2026-11-06_2026-12-03.md'}
d['gsc_pull_status_20261205']['ga4_note'] = 'GA4 pulled by another window (commit a75efa1) through 2026-12-03; GSC still stale at 10-31'
d['data_status_20261205'] = {'ga4': 'available_to_2026-12-03', 'gsc': 'stale_2026-10-31', 'gsc_blocker': 'proxy 7890 down'}

if 'P0-GA4-CHANNEL-BOT-20261205' not in ids:
    nf.append({
        'id': 'P0-GA4-CHANNEL-BOT-20261205', 'priority': 'P0', 'status': 'pending',
        'assigned_to': ['window4', '分析师'],
        'task': 'GA4 11-06~12-03 渠道异常核查：Direct 4744/4808(98.7%)、Organic Search 仅 11、AI Assistant 10、Referral 6，`(not set)` 落地 1589 sessions engagement 0.1%、/api/og 被计入 23 次，avg 12.0s、0 key events → 判定机器流量为主。需：① 加 GA4 内网/机器人过滤规则；② 对照 Cloudflare 请求 UA/ASN 分布验证；③ 给出清洗后真实自然流量基线，作为后续 SEO 验收口径',
        'source': 'ga4_channel_audit_20261205', 'created_at': TS, 'completed_at': None,
        'evidence': 'GA4 file: gsc-ga4-report/ga4_2026-11-06_2026-12-03.md (generated 2026-12-05T01:05Z)',
        'reopen_reason': '', 'reopened_at': ''})
    print('new P0 todo added')

d['last_updated'] = TS
d['last_action'] = 'analyst r46b: GA4 channel audit (Direct 98.7% / organic 11) + status correction'
d['pending_count_20261205'] = len([t for t in nf if t.get('status') == 'pending'])
json.dump(d, open(sp, 'w', encoding='utf-8-sig'), ensure_ascii=False, indent=2)
print('pending now', d['pending_count_20261205'], 'focus', len(nf))

# 日志追加
lp = os.path.join(P, 'window_logs', 'analyst_2026-12-05.md')
s3 = open(lp, encoding='utf-8').read()
if 'r46b' not in s3:
    open(lp, 'a', encoding='utf-8').write("""

## r46b 修正（推送时发现远端 GA4 已到位）
- 远端 `a75efa1 GA4 data 2026-12-05`，27 个 ga4_*.md 覆盖至 2026-12-03 → 原"GA4 无法拉取"判断修正为：GA4 已到位、GSC 仍断供。
- GA4 实读（11-06~12-03）：4,808 sessions / 4,596 users / engaged 303（6.3%）/ 12.0s / 0 key events；Direct 98.7%、Organic Search **11**、`(not set)` 落地 1,589（0.1%）、`/submit` 241（61.4%）。
- 新发现 P0：机器流量为主 + 自然搜索归零 → 新开 `P0-GA4-CHANNEL-BOT-20261205`。
- 剩余 pending：_**见 state.json pending_count_20261205**_（+1）。
""")
    print('log appended')
print('done')
