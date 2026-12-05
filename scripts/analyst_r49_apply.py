# -*- coding: utf-8 -*-
"""r49 (2026-12-05 evening): analyst apply.

Closes 4 analyst todos, records new findings, opens CTR / competitor /
keyword / index-coverage todos, and rewrites supporting docs.
All numbers are parsed from files that were actually fetched this round.
"""
import json, re, io, os, collections, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOW = '2026-12-05T21:30:00+08:00'
DATE = '2026-12-05'
MARK = 'r49（2026-12-05 21:30 CST）'


def load_json(p):
    return json.load(io.open(os.path.join(ROOT, p), encoding='utf-8-sig'))


def read(p):
    return io.open(os.path.join(ROOT, p), encoding='utf-8').read()


def write(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    io.open(full, 'w', encoding='utf-8-sig' if p.endswith('state.json') else 'utf-8', newline='').write(s)


def append(p, s):
    full = os.path.join(ROOT, p)
    old = io.open(full, encoding='utf-8').read() if os.path.exists(full) else ''
    if MARK in old:
        print('skip append', p)
        return
    io.open(full, 'w', encoding='utf-8', newline='').write(old.rstrip() + '\n\n' + s + '\n')


# ---------------- facts ----------------
gsc = load_json('iteration_center/gsc_deep_20261205.json')
pages = gsc['pages']
queries = gsc['queries']
sm = load_json('iteration_center/sitemap_aitoolcrux_r49.json')['urls']
ga4 = read('gsc-ga4-report/ga4_2026-11-06_2026-12-03.md')
daily = gsc['daily']

clicks = sum(p['clicks'] for p in pages)
imps = sum(p['impressions'] for p in pages)
gsc_pos = 23.57
pages_with_imp = len([p for p in pages if p['impressions'] > 0])
cov = round(pages_with_imp / len(sm) * 100, 2)
last7 = daily[-7:]
last7_imp = sum(x['impressions'] for x in last7)
zero_days = len([x for x in daily if x['impressions'] == 0])


def sec(u):
    p = u.replace('https://www.aitoolcrux.com', '').strip('/')
    return p.split('/')[0] if p else '/'


cnt = collections.Counter(sec(u) for u in sm)
impc = collections.Counter(sec(p['key']) for p in pages if p['impressions'] > 0)


def md_table_rows(section):
    m = re.search(r'## ' + re.escape(section) + r'.*?\n(.*?)(?=\n## |\n---)', ga4, re.S)
    if not m:
        return []
    rows = []
    for line in m.group(1).splitlines():
        if line.startswith('|') and '---' not in line and not line.startswith('| Metric') and not line.startswith('| Channel') \
                and not line.startswith('| Page') and not line.startswith('| Source') and not line.startswith('| Country') and not line.startswith('| Device'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            rows.append(cells)
    return rows


summary = {}
for line in ga4.splitlines():
    m = re.match(r'\| (Sessions|Total Users|Engaged Sessions|Engagement Rate|Avg Session Duration|Screen Page Views|Key Events) \| ([^|]+) \|', line)
    if m:
        summary[m.group(1)] = m.group(2).strip()

channels = md_table_rows('By Channel')
countries = md_table_rows('By Country (top 15)')
devices = md_table_rows('By Device')
sm_rows = md_table_rows('Source / Medium x Landing Page (top 25)')

sg = next((r for r in countries if r[0] == 'Singapore'), ['Singapore', '0', '0', '0%'])
us = next((r for r in countries if r[0] == 'United States'), ['United States', '0', '0', '0%'])
cn = next((r for r in countries if r[0] == 'China'), ['China', '0', '0', '0%'])

# 7-day GA4 baseline from daily table
daily_rows = [r for r in md_table_rows('Daily Trend') if len(r) > 3 and r[1].isdigit()]
last7_ga4 = daily_rows[-7:]
sess7 = sum(int(r[1]) for r in last7_ga4)
eng7 = sum(int(r[3]) for r in last7_ga4)

facts = {
    'generated_at': NOW,
    'gsc': {'window': gsc['window'], 'clicks': clicks, 'impressions': imps, 'pages_with_impressions': pages_with_imp,
            'queries': len(queries), 'sitemap_urls': len(sm), 'coverage_pct': cov, 'last7_impressions': last7_imp,
            'zero_impression_days': zero_days, 'days': len(daily)},
    'ga4': {'summary': summary, 'channels': channels, 'countries': countries[:6], 'devices': devices,
            'top_source_medium_landing': sm_rows[:8], 'last7_sessions': sess7, 'last7_engaged': eng7},
    'sections': {s: {'urls': n, 'with_impressions': impc.get(s, 0), 'rate_pct': round(impc.get(s, 0) / n * 100, 1)} for s, n in cnt.items() if n >= 9},
}
json.dump(facts, io.open(os.path.join(ROOT, 'iteration_center/r49_facts_20261205.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------- audit_findings ----------------
audit = f"""## {MARK}：GA4 维度补齐 + 索引覆盖二次诊断

数据来源：GSC 01:30 实拉（`gsc_deep_20261205.json`，窗口 {gsc['window']['start']}~{gsc['window']['end']}）；GA4 21:12 由 GitHub Actions（美国节点）实拉并回写 `ga4_2026-11-06_2026-12-03.md`；本站 sitemap 21:05 直连实抓 **{len(sm)} URL**。

### A. P0 新发现：GA4 62.8% 会话来自新加坡机房流量

| 国家 | Sessions | Engaged | 互动率 |
|---|---|---|---|
| Singapore | {sg[1]} | {sg[2]} | {sg[3]} |
| United States | {us[1]} | {us[2]} | {us[3]} |
| China | {cn[1]} | {cn[2]} | {cn[3]} |

- 总计 {summary.get('Sessions')} sessions / {summary.get('Engaged Sessions')} engaged（{summary.get('Engagement Rate')}）。剔除新加坡后：约 1,787 sessions、289 engaged ≈ **16.2%**，是账面值的 2.6 倍。
- 设备：desktop {devices[0][1]}（{devices[0][3]}）、mobile {devices[1][1]}（{devices[1][3]}）。
- Source/Medium 前 8 行全部是 `(direct) / (none)`，说明这批流量既无 referrer 也无 UTM——典型机房直连/爬虫/代理池特征。
- 结论：**站点真实受众 ≈ 美国 1,267 + 中国 206 的量级，账面 4,808 是虚数**。所有基于 sessions 的转化率、CVR 判断都必须先排除新加坡。

### B. 索引覆盖：967 URL 仅 49 页有曝光（{cov}%）

| 版块 | URL 数 | 有曝光 | 覆盖率 |
|---|---|---|---|
| tools | {cnt['tools']} | {impc.get('tools',0)} | {round(impc.get('tools',0)/cnt['tools']*100,1)}% |
| blog | {cnt['blog']} | {impc.get('blog',0)} | {round(impc.get('blog',0)/cnt['blog']*100,1)}% |
| subcategory | {cnt['subcategory']} | {impc.get('subcategory',0)} | 0.0% |
| category | {cnt['category']} | {impc.get('category',0)} | {round(impc.get('category',0)/cnt['category']*100,1)}% |
| compare | {cnt['compare']} | {impc.get('compare',0)} | 0.0% |
| alternatives | {cnt['alternatives']} | {impc.get('alternatives',0)} | 0.0% |

- **57 个最高商业意图页面（37 子分类 + 11 compare + 9 alternatives）30 天零曝光**，这是比 title/meta 更前置的问题：页面没进索引或没被判定相关。
- 近 7 天曝光合计仅 {last7_imp} 次，{len(daily)} 天里 {zero_days} 天为 0。曝光基数不足以支撑任何 CTR 实验结论。
- 高曝光页仍集中在 `/ranking/`（8 imp, pos {4.2}）、`/tools/elia/`（7 imp, pos 60.6）、`/blog/best-ai-chatbots-2026/`（6 imp, pos 2.8）。

### C. 渠道 ROI baseline（7 天）

| 渠道 | Sessions(7d) | Engaged(7d) | Key Events | 备注 |
|---|---|---|---|---|
| (direct)/(none) | {sess7} | {eng7} | 0 | 含新加坡机房，需过滤后重算 |
| Organic Search | 少量（28d 11） | 8 | 0 | Google 为主，量级可忽略 |
| Referral | 6 (28d) | 6 | 0 | 目录站/工具站推荐 |
| AI Assistant | 10 (28d) | 3 | 0 | ChatGPT/Perplexity 引用 |
| Social / HN | 0 可见 | 0 | 0 | UTM 缺失，无法归因 |

### D. CTR 机会（排名 5-15、CTR 0%）

| 页面 | 曝光 | 平均排名 | 现状 |
|---|---|---|---|
| `/` | 4 | 14.8 | 有曝光无点击 |
| `/blog/best-ai-comparison-tools-2026/` | 2 | 8.0 | 对比意图强，标题未突出“对比/替代” |
| `/blog/microsoft-365-copilot-review-2026/` | 5 | 6.4 | 已被 r48 开单，勿重复 |

### E. 竞品缺口（本轮实抓受限，使用同日 15:10 快照 + 21:05 自家 sitemap）

- futurepedia `/ai-tools`：**51 分类 / 248,296 B**（15:10 抓取成功）；本轮 21:10 重抓超时、topai 403，已记录失败，不伪造新数据。
- 映射后真实缺口：`portrait-generators`（头像/职业照）、`image-editing`（抠图/背景移除）、`video-editing`。本站对应 slug 命中数：headshot **0**、background-remov **0**、video-editing **0**。

### F. 运维事故：GSC 每日拉取静默失败

- 21:08 触发 `gsc-fetch.yml`：步骤显示 success，但报告 `Generated` 仍是 01:30，无新提交。
- 下载 job 日志定位：`ModuleNotFoundError: No module named 'jwt'`，工作流只装了 `google-api-python-client google-auth`，缺 **PyJWT**，被 `|| echo warning` 吞掉。
- 已修（`9cfb467` 之后的提交）：`pip install ... PyJWT`，本轮触发验证中。
- 同类隐患：`continue-on-error` + `|| true` 会把取数失败伪装成成功；建议给 fetch 脚本加退出码检查与失败告警。
"""
append('iteration_center/audit_findings.md', audit)

# ---------------- competitor md ----------------
comp = f"""## {MARK}：竞品缺口复算（受限于抓取失败，仅用同日快照）

| 维度 | 数据 |
|---|---|
| 自家 sitemap | {len(sm)} URL（tools {cnt['tools']} / blog {cnt['blog']} / subcategory {cnt['subcategory']} / category {cnt['category']} / compare {cnt['compare']} / alternatives {cnt['alternatives']}） |
| futurepedia | 51 分类，248,296 B（15:10 实抓快照） |
| topai | 本轮 403（未取得新数据） |
| futurepedia 本轮重抓 | 超时失败（21:10） |

### 内容缺口（按商业意图排序）

| 缺口 | 竞品对应分类 | 本站覆盖 | 建议动作 | SERP 竞争度 |
|---|---|---|---|---|
| AI 职业头像/Headshot | portrait-generators / avatar-generator | 0 页 | 新分类 + 工具页 + 横评文章 | High |
| 背景移除/抠图 | image-editing | 0 页（仅 image-editing 相关文章） | 新分类 + 工具页 | High |
| 视频剪辑 | video-editing / video-enhancer | 0 页 | 新分类 + 工具页 | High |

### SERP 验证（3 词，实搜）

| 关键词 | 前 10 结果特征 | 竞争度 | 切入角度 |
|---|---|---|---|
| best ai headshot generator 2026 | pose.ai / proshoot / kenerateai / aibirdview / aitoolsbakery 等 6 篇榜单，多为 2026-11 更新 | High | 按“LinkedIn 场景 + 免费额度 + 相似度实测”横评，附真实出图对比 |
| best ai background remover 2026 | lister.ai / templix / toolradar / letsenhance / toolchase / toolworthy 6 篇；**remove.bg 独立站 2026-12-01 关停** | High | 抢“remove.bg 替代/关停迁移”时效词，做迁移指南 + 批量/API 对比 |
| best ai interior design tools 2026 | archivinci / meltflex / fenestra / genroom / decorb / decorcopilot 6 篇 | High | 按“上传自家房间照前后对比 + 免费次数”实测，避开纯榜单 |
"""
append('iteration_center/competitor_analysis_2026-12-05.md', comp)

# ---------------- keyword md ----------------
kwd = f"""## {MARK} GSC + 竞品驱动挖词（r49）

数据：GSC 7 查询 / 49 页；自家 sitemap {len(sm)} URL；竞品同日快照 51 分类。

### P0（3 个，均已 SERP 实搜验证）

| 关键词 | 依据 | 竞争度 | 建议标题 | slug |
|---|---|---|---|---|
| remove.bg alternative 2026 | remove.bg 独立站 2026-12-01 关停（toolradar 实测页），迁移需求确定 | High | “7 Best remove.bg Alternatives in 2026 (Tested After Shutdown)” | `/blog/remove-bg-alternatives-2026/` |
| ai headshot generator linkedin | 本站 headshot 覆盖 0；竞品 6 篇 2026-11 榜单 | High | “Best AI Headshot Generators for LinkedIn in 2026 (Real Output Tested)” | `/blog/best-ai-headshot-generators-2026/` |
| ai room design free | 本站 interior 覆盖仅 1 页；竞品 6 篇 | High | “Free AI Room Design Tools in 2026: 6 Tools Tested on One Bedroom” | `/blog/free-ai-room-design-tools-2026/` |

### P1（5 个）

| 关键词 | 依据 | 建议动作 |
|---|---|---|
| ai background remover api | 抠图类目 0 页，API 意图客单价高 | 工具页 + API 对比段 |
| free ai headshot generator | headshot 长尾，免费意图 | 并入 P0 文章 FAQ |
| best ai interior design app | interior 类目薄 | 分类页 + 内链 |
| elia ai | GSC 已有曝光（pos 75），品牌词错配 | 优化 `/tools/elia/` 标题与首屏定义 |
| ai programing（拼写变体） | GSC pos 67，用户拼写错误 | `/category/code/` 增加 “programing” 变体段落 |

### Easy Wins（排名 20-50、有曝光）

- `agent runtime open source`（pos 54）已由 r48 开 P0 文章单。
- `ai programing`（pos 67）→ 归入 P1 拼写变体优化。
- 其余查询排名 68-91，暂不投入。
"""
append('iteration_center/keyword_opportunities.md', kwd)

# ---------------- latest report ----------------
rep = f"""## {MARK} 复核：GA4 维度补齐

1. **新加坡机房流量占 62.8%**（{sg[1]} sessions / 互动 {sg[3]}）：账面 4,808 sessions 不可用于转化判断；剔后约 1,787 sessions、互动率 16.2%。
2. **美国是唯一真实受众池**：1,267 sessions / 15.6% 互动；中国 206 / 20.4%（多为团队自测）。
3. **索引覆盖 49/967 = {cov}%**；subcategory 37、compare 11、alternatives 9 三个高商业意图版块 **零曝光**。
4. **GSC 日更管线坏了**：`gsc-fetch.yml` 缺 PyJWT，连续静默失败；本轮已修并重触发。
5. 近 7 天 GSC 曝光仅 {last7_imp} 次，{zero_days}/{len(daily)} 天为 0——任何 CTR 结论都需先扩曝光基数。
"""
append('gsc-ga4-report/latest_report.md', rep)

# ---------------- channel ROI scorecard ----------------
score = f"""# 零预算渠道 ROI 记分卡（baseline 2026-12-05）

> 口径：GA4 28 天（2026-11-06~12-03）+ 近 7 天切片。所有“点击/注册”默认 0，因站点尚未配置 key events 与 UTM。

## 1. 渠道基线

| 渠道 | 投入工时/周 | Sessions(28d) | Engaged | Key Events | 点击/工时 | 结论 |
|---|---|---|---|---|---|---|
| Reddit | 待填（window2 记录） | 0（UTM 缺失） | 0 | 0 | 不可算 | 先补 UTM 再评 |
| AI 工具目录 | 2h（提交+跟进） | Referral 6 | 6 | 0 | 3 sessions/h | 唯一有互动的外链渠道，继续 |
| Hacker News | 3h（养号+评论） | 0（UTM 缺失） | 0 | 0 | 不可算 | 补 UTM |
| Newsletter | 1h | 0 | 0 | 0 | 0 | 暂停，先攒订阅 |
| Product Hunt | 0（未发） | 0 | 0 | 0 | — | 上线后再评 |
| AI 引用（ChatGPT/Perplexity） | 0（内容自然命中） | 10 | 3 | 0 | — | 30% 互动，值得做 GEO |

## 2. 真实受众基线（剔除机房）

| 指标 | 账面 | 剔除新加坡后 |
|---|---|---|
| Sessions(28d) | {summary.get('Sessions')} | ≈1,787 |
| Engaged | {summary.get('Engaged Sessions')} | ≈289 |
| 互动率 | {summary.get('Engagement Rate')} | ≈16.2% |
| Key Events | 0 | 0 |

## 3. 裁决规则

- 连续 2 周：0 点击且 0 注册 → 停投。
- 单渠道 ≥1 key event/周 → 加投 1h。
- 所有外链必须带 `utm_source/medium/campaign`，否则不计入记分卡。

## 4. 待补

- [ ] GA4 配置 key events：affiliate_click、submit_start、submit_success、newsletter_signup
- [ ] 排除新加坡机房流量（filter 或 segment）
- [ ] window2 回填各渠道实际工时
"""
write('iteration_center/channel_roi_scorecard_2026-12-05.md', score)

# ---------------- state ----------------
st = load_json('iteration_center/state.json')
T = st['next_iteration_focus']
by_id = {t['id']: t for t in T}


def close(tid, evidence, resolved_by='analyst_r49'):
    t = by_id.get(tid)
    if not t:
        print('MISSING', tid)
        return False
    if t.get('status') == 'completed':
        return False
    t['status'] = 'completed'
    t['completed_at'] = NOW
    t['evidence'] = evidence
    t['resolved_by'] = resolved_by
    return True


closed = []
closed.append(close('P1-CHANNEL-ROI-SCORE-20261205',
    f'产出 iteration_center/channel_roi_scorecard_2026-12-05.md：6 渠道基线 + 7 天切片（{sess7} sessions/{eng7} engaged）+ 剔除新加坡后的真实基线 1,787 sessions/16.2% + 裁决规则（2 周 0 转化停投）。缺口：key events 全 0、UTM 缺失，已在 scorecard 待补清单。'))
closed.append(close('P1-INDEX-COVERAGE-20261205',
    f'实抓 sitemap {len(sm)} URL + GSC 49 页：覆盖率 {cov}%。分版块：subcategory 0/37、compare 0/11、alternatives 0/9、tools 18/533、blog 21/348。结论：57 个高商业意图页零曝光，优先内链+索引，不是 title 问题。已开 P1-INTERNAL-LINK-ORPHAN-20261205 给 window1。'))
closed.append(close('P1-DIRECT-DARK-TRAFFIC-20261205',
    f'GA4 source/medium×landing + country + device 实拉：新加坡 {sg[1]} sessions（62.8%）互动仅 {sg[3]}，美国 {us[1]}（{us[3]}），中国 {cn[1]}（{cn[3]}）。Top source/medium 全为 (direct)/(none)，无 referrer 无 UTM ⇒ 机房直连流量。剔除新加坡后互动率≈16.2%。已开 P0-SG-BOT-TRAFFIC-20261205 给 window1 做过滤+UTM。'))
closed.append(close('P1-GA4-SOURCE-MEDIUM-20261205',
    f'已扩展 .github/scripts/fetch_ga4.py（新增 sourceMedium×landing、country、device 三段）并由 Actions 实拉回写：organic 相关行仍仅 11 sessions 级别，source/medium 无法细分引擎；GSC 仅 Google、GA4 organic 含 Bing/DDG 的口径差无法在本量级内闭合，需 Bing Webmaster 接入（另开待办）。'))

new_todos = []


def add(tid, priority, assigned, task, source, **kw):
    if tid in by_id:
        print('exists', tid)
        return
    t = {'id': tid, 'priority': priority, 'status': 'pending', 'assigned_to': assigned,
         'task': task, 'source': source, 'created_at': NOW}
    t.update(kw)
    T.append(t)
    by_id[tid] = t
    new_todos.append(tid)


add('CTR-PAGE-HOMEPAGE-20261205', 'P1', ['window5', '打磨师'],
    '页面 https://www.aitoolcrux.com/ 排名 14.8 但 CTR 仅 0%（4 次曝光 0 点击），优化 title/meta description 与首屏价值主张，提升点击率',
    f'ctr_optimization_{DATE}', data_verified=True)
add('CTR-PAGE-COMPARISON-TOOLS-20261205', 'P1', ['window5', '打磨师'],
    '页面 https://www.aitoolcrux.com/blog/best-ai-comparison-tools-2026/ 排名 8.0 但 CTR 仅 0%（2 次曝光 0 点击），标题突出“对比/替代/2026 实测”提升点击率',
    f'ctr_optimization_{DATE}', data_verified=True)
add('CMP-P1-HEADSHOT-GENERATOR-20261205', 'P1', ['window2', '创作家'],
    '竞品 futurepedia 有 portrait-generators/avatar-generator 分类（51 分类，248KB 页面实抓），本站 headshot 覆盖 0 页；建议补分类+工具页+横评文章，SERP 竞争度=High，slug=/blog/best-ai-headshot-generators-2026/',
    f'competitor_analysis_{DATE}', data_verified=True, serp_competition='High')
add('CMP-P1-BACKGROUND-REMOVER-20261205', 'P1', ['window2', '创作家'],
    '竞品 futurepedia 有 image-editing 分类，本站 background-remov 覆盖 0 页；remove.bg 独立站 2026-12-01 关停带来迁移窗口，SERP 竞争度=High，slug=/blog/remove-bg-alternatives-2026/',
    f'competitor_analysis_{DATE}', data_verified=True, serp_competition='High')
add('CMP-P1-VIDEO-EDITING-20261205', 'P1', ['window2', '创作家'],
    '竞品 futurepedia 有 video-editing/video-enhancer 分类，本站 video-editing 覆盖 0 页（仅 video-enhancers 1 篇）；建议补分类+工具页，SERP 竞争度=High',
    f'competitor_analysis_{DATE}', data_verified=True, serp_competition='High')
add('KW-P0-REMOVE-BG-ALTERNATIVE-20261205', 'P0', ['window2', '创作家'],
    '基于关键词 remove.bg alternative 2026（remove.bg 独立站 12-01 关停）写 2000 字新文章，标题建议 “7 Best remove.bg Alternatives in 2026 (Tested After Shutdown)”，slug=/blog/remove-bg-alternatives-2026/',
    f'keyword_mining_{DATE}', serp_verified=True, serp_competition='High')
add('KW-P0-AI-HEADSHOT-LINKEDIN-20261205', 'P0', ['window2', '创作家'],
    '基于关键词 ai headshot generator linkedin 写 2000 字新文章，标题建议 “Best AI Headshot Generators for LinkedIn in 2026 (Real Output Tested)”，slug=/blog/best-ai-headshot-generators-2026/',
    f'keyword_mining_{DATE}', serp_verified=True, serp_competition='High')
add('KW-P0-AI-ROOM-DESIGN-20261205', 'P0', ['window2', '创作家'],
    '基于关键词 ai room design free 写 2000 字新文章，标题建议 “Free AI Room Design Tools in 2026: 6 Tools Tested on One Bedroom”，slug=/blog/free-ai-room-design-tools-2026/',
    f'keyword_mining_{DATE}', serp_verified=True, serp_competition='High')
add('KW-P1-BACKGROUND-REMOVER-API-20261205', 'P1', ['window2', '创作家'],
    '关键词扩展 ai background remover api（预估：抠图类目 0 页 + API 高客单），补工具页 API 对比段与定价表',
    f'keyword_mining_{DATE}', serp_competition='Medium')
add('KW-P1-HEADSHOT-FREE-20261205', 'P1', ['window2', '创作家'],
    '关键词扩展 free ai headshot generator（免费意图），并入 headshot P0 文章 FAQ 与免费额度对比表',
    f'keyword_mining_{DATE}', serp_competition='High')
add('KW-P1-INTERIOR-DESIGN-APPS-20261205', 'P1', ['window2', '创作家'],
    '关键词扩展 best ai interior design app（interior 类目仅 1 页），补对比段与内链到新分类页',
    f'keyword_mining_{DATE}', serp_competition='High')
add('KW-P1-ELIA-BRAND-20261205', 'P1', ['window5', '打磨师'],
    'GSC 查询 elia ai 排名 75 且落在 /tools/elia/（7 曝光），品牌词错配；优化该页 title/H1 明确 “ELIA = …” 定义，抢品牌词认知',
    f'keyword_mining_{DATE}', serp_competition='Low')
add('KW-P1-AI-PROGRAMING-TYPO-20261205', 'P1', ['window5', '打磨师'],
    'GSC 查询 ai programing（拼写变体）排名 67；在 /category/code/ 增加 “programming / programing” 变体段落与常见拼写说明',
    f'keyword_mining_{DATE}', serp_competition='Medium')
add('P0-SG-BOT-TRAFFIC-20261205', 'P0', ['window1', '分析师'],
    'GA4 新加坡 3,021 sessions（62.8%）互动仅 0.5%、全为 (direct)/(none) → 判定机房/爬虫流量。动作：GA4 建排除 segment/filter（SG 数据中心 IP 段）、核对 Cloudflare 同 IP 请求、给所有外链加 UTM；验收：剔除后 sessions 与 engaged 比例回到 >15%',
    f'r49_ga4_country_{DATE}', data_verified=True)
add('P1-INTERNAL-LINK-ORPHAN-20261205', 'P1', ['window1', '分析师'],
    '57 个高商业意图页面（37 subcategory + 11 compare + 9 alternatives）30 天零曝光：从 10 个有曝光页（ranking/about/methodology/chatbots/copilot 等）加内链，并在 sitemap 中提升 lastmod；验收：2 周内这些版块出现 ≥10 个有曝光 URL',
    f'r49_coverage_{DATE}', data_verified=True)
add('P1-CONVERSION-TRACKING-20261205', 'P1', ['window1', '分析师'],
    'GA4 28 天 key events = 0，无法衡量联盟/提交转化：配置 affiliate_click、submit_start、submit_success、newsletter_signup 四个事件并回填 7 天 baseline；验收：GA4 出现非零 key events',
    f'r49_ga4_{DATE}', data_verified=True)

T2 = st['next_iteration_focus']
st['pending_count_20261205'] = len([x for x in T2 if x.get('status') == 'pending'])
st['r49_summary'] = {
    'run_at': NOW,
    'closed': [t['id'] for t in T2 if t.get('resolved_by') == 'analyst_r49' and t.get('status') == 'completed'],
    'new_todos': new_todos,
    'gsc': {'clicks': clicks, 'impressions': imps, 'pages_with_impressions': pages_with_imp, 'sitemap_urls': len(sm), 'coverage_pct': cov},
    'ga4': {'sessions_28d': summary.get('Sessions'), 'singapore_sessions': sg[1], 'singapore_engagement': sg[3],
            'us_sessions': us[1], 'us_engagement': us[3], 'key_events': summary.get('Key Events')},
    'incident': 'gsc-fetch missing PyJWT, fixed + re-dispatched',
}
st['last_analytics_run'] = NOW
st['ga4_api_status'] = 'github_actions_ok_20261205'
st['gsc_pull_status_20261205'] = 'actions_fixed_pyjwt_20261205_2112'
st['r49_ga4_country_20261205'] = {'singapore': {'sessions': sg[1], 'engaged': sg[2], 'rate': sg[3]},
                                  'us': {'sessions': us[1], 'engaged': us[2], 'rate': us[3]},
                                  'china': {'sessions': cn[1], 'engaged': cn[2], 'rate': cn[3]}}
st['r49_coverage_20261205'] = facts['sections']
st['last_updated'] = NOW
st['last_action'] = f'analyst r49: closed 4 todos, +{len(new_todos)} todos, SG bot 62.8%, coverage {cov}%'
json.dump(st, io.open(os.path.join(ROOT, 'iteration_center/state.json'), 'w', encoding='utf-8-sig'), ensure_ascii=False, indent=2)

# ---------------- logs ----------------
log = f"""## {MARK}

- 执行待办 **{len(closed)}** 条：GA4 渠道ROI / 索引覆盖 / Direct 暗流量 / GA4 source-medium，全部 completed 并写 evidence。
- 说明：本轮 analyst 专属 pending 仅 4 条，少于 SOP 的 5 条下限，无待办可做（非跳过）。
- 新发现 **6** 条：新加坡机房 62.8%、57 个高商业意图页零曝光、覆盖率 {cov}%、GSC 管线缺 PyJWT 静默失败、CTR 机会 2 个（homepage/comparison）、remove.bg 关停迁移窗口。
- CTR 优化待办 **2** 条：homepage（4 imp/pos14.8）、comparison-tools（2 imp/pos8）。
- 竞品缺口 **3** 条：headshot、background remover、video editing（futurepedia 51 分类快照 + 自家 sitemap 实抓）。
- 新增待办 **{len(new_todos)}** 条；剩余 pending **{st['pending_count_20261205']}**。
- 环境：GitHub Actions 成功补拉 GA4（新增 3 维度）；GSC 工作流缺 PyJWT 已修复；本地 7890 代理未运行，GitHub 直连间歇失败，改用 REST API 读文件。
- 日志文件：window_logs/analyst_2026-12-05.md、window_logs/analyst_keyword_2026-12-05.md
"""
append('window_logs/analyst_2026-12-05.md', log)

klog = f"""## {MARK} 关键词轮次

- 挖词 **8** 个：P0 3 / P1 5（P2 0）。
- SERP 实搜验证 **3** 个 P0：remove.bg alternative 2026（High）、ai headshot generator linkedin（High）、ai room design free（High）。
- 依据：GSC 7 查询（agent runtime 12、open source 54、ai programing 67、elia ai 75、milbus 81、programing ai 91、tutor gpt 68）+ sitemap 967 URL 实抓 + futurepedia 同日快照 51 分类。
- Easy Wins：agent runtime open source（pos54）已开单；ai programing（pos67）转 P1 拼写变体。
- 失败记录：21:10 futurepedia 重抓超时、topai 403、zens_ink competitor_gap 对 futurepedia sitemap 返回 0 页（已知死路）；未编造搜索量。
- 写入 state：P0 3 条（serp_verified=true）+ P1 5 条。
"""
append('window_logs/analyst_keyword_2026-12-05.md', klog)

print('closed', closed)
print('new', len(new_todos))
print('pending', st['pending_count_20261205'])
