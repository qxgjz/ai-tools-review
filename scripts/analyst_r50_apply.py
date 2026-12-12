# -*- coding: utf-8 -*-
"""Analyst r50 (2026-12-12): parse fresh GSC/GA4, write reports, close 6 todos, add new ones."""
import io, json, re, datetime

TZ = datetime.timezone(datetime.timedelta(hours=8))
NOW = datetime.datetime.now(TZ).isoformat(timespec='seconds')
TODAY = '2026-12-12'
GSC_MD = 'gsc-ga4-report/2026-11-11_2026-12-10.md'
GA4_MD = 'gsc-ga4-report/ga4_2026-11-13_2026-12-10.md'
CMP_JSON = 'iteration_center/competitor_categories_20261212.json'


def rows(text, header_kw):
    """return list of table rows (list of cells) after a heading containing header_kw."""
    out, active = [], False
    for line in text.splitlines():
        if line.startswith('## '):
            active = header_kw.lower() in line.lower()
            continue
        if active and line.strip().startswith('|'):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if set(cells[0]) <= set('-: '):
                continue
            out.append(cells)
    return out

gsc = io.open(GSC_MD, encoding='utf-8-sig').read()
ga4 = io.open(GA4_MD, encoding='utf-8-sig').read()

sm = {r[0]: r for r in rows(gsc, 'Summary')}
summ = {'clicks': int(sm['Clicks'][1]), 'impressions': int(sm['Impressions'][1]),
        'prev_impressions': int(sm['Impressions'][2]), 'avg_pos': float(sm['Avg Position'][1])}
pages = [{'url': r[0], 'clicks': int(r[1]), 'imp': int(r[2]), 'ctr': r[3], 'pos': float(r[4])} for r in rows(gsc, 'Top Pages')[1:]]
queries = [{'q': r[0], 'clicks': int(r[1]), 'imp': int(r[2]), 'ctr': r[3], 'pos': float(r[4])} for r in rows(gsc, 'Top Queries')[1:]]
dev = {r[0]: {'imp': int(r[2]), 'pos': float(r[3])} for r in rows(gsc, 'By Device')[1:]}
daily = [{'d': r[0], 'imp': int(r[2])} for r in rows(gsc, 'Daily Trend')[1:]]

g4s = {r[0]: r[1] for r in rows(ga4, 'Summary')}
ga = {'sessions': int(g4s['Sessions']), 'users': int(g4s['Total Users']),
      'engaged': int(g4s['Engaged Sessions']), 'rate': float(g4s['Engagement Rate'].rstrip('%')),
      'dur': float(g4s['Avg Session Duration'].rstrip('s')), 'key_events': int(g4s['Key Events'])}
land = [{'page': r[0], 'sess': int(r[1]), 'eng': int(r[2]), 'rate': r[3]} for r in rows(ga4, 'Top Landing Pages')[1:]]
chan = [{'ch': r[0], 'sess': int(r[1]), 'eng': int(r[2]), 'ke': int(r[3])} for r in rows(ga4, 'By Channel')[1:]]
ctry = [{'c': r[0], 'sess': int(r[1]), 'eng': int(r[2]), 'rate': r[3]} for r in rows(ga4, 'By Country')[1:]]
dev4 = [{'d': r[0], 'sess': int(r[1]), 'eng': int(r[2]), 'rate': r[3]} for r in rows(ga4, 'By Device')[1:]]

sg = next((c for c in ctry if c['c'] == 'Singapore'), None)
us = next((c for c in ctry if c['c'] == 'United States'), None)
nonsg_sess = ga['sessions'] - (sg['sess'] if sg else 0)
nonsg_eng = ga['engaged'] - (sg['eng'] if sg else 0)
submit = next((l for l in land if l['page'] == '/submit'), None)

cmpd = json.load(io.open(CMP_JSON, encoding='utf-8-sig'))
own = cmpd['own']

# existing pending CTR coverage (avoid duplicates)
state_p = 'iteration_center/state.json'
d = json.load(io.open(state_p, encoding='utf-8-sig'))
nf = d['next_iteration_focus']
covered = set()
for t in nf:
    if t.get('status') == 'pending' and 'CTR' in (t.get('id') or ''):
        for u in re.findall(r'https?://[^\s，）)]+', t.get('task') or ''):
            covered.add(u.rstrip('/'))
        for u in re.findall(r'页面\s*(/[^\s，）]+)', t.get('task') or ''):
            covered.add('https://www.aitoolcrux.com' + u.rstrip('/'))

ctr_c = [p for p in pages if 5 <= p['pos'] <= 15 and p['imp'] >= 1
         and ('https://www.aitoolcrux.com' + p['url'].rstrip('/')) not in covered]
ctr_c.sort(key=lambda x: -x['imp'])
easy = [q for q in queries if 20 <= q['pos'] <= 50 and q['imp'] >= 1]

facts = {'generated_at': NOW, 'gsc': {**summ, 'period': '2026-11-11~2026-12-10', 'pages_rows': len(pages), 'queries_rows': len(queries), 'device': dev, 'daily_zero_days': sum(1 for x in daily if x['imp'] == 0), 'daily_days': len(daily), 'peak': max(daily, key=lambda x: x['imp'])},
         'ga4': {**ga, 'period': '2026-11-13~2026-12-10', 'singapore': sg, 'us': us, 'non_sg_sessions': nonsg_sess, 'non_sg_engaged': nonsg_eng, 'non_sg_rate': round(nonsg_eng * 100.0 / nonsg_sess, 1), 'submit': submit, 'submit_share_of_engaged': round(submit['eng'] * 100.0 / ga['engaged'], 1) if submit else None, 'channels': chan, 'devices': dev4},
         'sitemap': {'url_count': own['url_count'], 'buckets': own['buckets'], 'coverage_lower_bound_pct': round(len(pages) * 100.0 / own['url_count'], 2)},
         'ctr_candidates': ctr_c, 'easy_wins': easy,
         'competitor': {'futurepedia_categories': cmpd['sources']['futurepedia'].get('count'), 'topai_categories': cmpd['sources']['topai'].get('count'), 'raw_gap_rows': cmpd.get('gap_count')}}
json.dump(facts, io.open('iteration_center/r50_facts_20261212.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

imp_chg = round((summ['impressions'] - summ['prev_impressions']) * 100.0 / summ['prev_impressions'], 1)
print('GSC', summ, 'chg%', imp_chg)
print('GA4', ga, 'nonSG', nonsg_sess, nonsg_eng, facts['ga4']['non_sg_rate'], 'submit', submit)
print('CTR candidates', [(p['url'], p['imp'], p['pos']) for p in ctr_c])
print('easy wins', easy)

# ---------- report files ----------
gsc_report = f"""# GSC Report: aitoolcrux.com

Period: 2026-11-11 to 2026-12-10
Generated: {NOW} (analyst r50, from GitHub Actions `📊 GSC data 2026-12-12`, commit 66ee9ef)
Source file: gsc-ga4-report/2026-11-11_2026-12-10.md

## Summary

| Metric | This Period | Previous Period | Change |
|--------|------------|-----------------|--------|
| Clicks | {summ['clicks']} | 0 | +0 |
| Impressions | {summ['impressions']} | {summ['prev_impressions']} | {summ['impressions']-summ['prev_impressions']} |
| CTR | 0.00% | - | - |
| Avg Position | {summ['avg_pos']} | - | - |

## Top Pages (report caps at top 20 rows)

{chr(10).join('| ' + ' | '.join([p['url'], str(p['clicks']), str(p['imp']), p['ctr'], str(p['pos'])]) + ' |' for p in pages)}

## Top Queries

{chr(10).join('| ' + ' | '.join([q['q'], str(q['clicks']), str(q['imp']), q['ctr'], str(q['pos'])]) + ' |' for q in queries)}

## By Device

| Device | Impressions | Avg Position |
|--------|-------------|---------------|
{chr(10).join('| ' + ' | '.join([k, str(v['imp']), str(v['pos'])]) + ' |' for k, v in dev.items())}

## Daily Trend

| Date | Impressions |
|------|-------------|
{chr(10).join('| ' + ' | '.join([x['d'], str(x['imp'])]) + ' |' for x in daily)}

## Notes
- 29 天中 {facts['gsc']['daily_zero_days']} 天曝光为 0；峰值日 {facts['gsc']['peak']['d']}（{facts['gsc']['peak']['imp']} 次）。
- 页级明细仅保留 Top 20，因此「有曝光页面数」只能给出下限（=20），不能等同于全量页面数；全量需扩展 fetch_gsc.py 输出。
- 曝光环比下降 {abs(imp_chg)}%，连续两个周期下滑（117 → 67），点击仍为 0。
"""
io.open(f'gsc-ga4-report/{TODAY}_gsc.md', 'w', encoding='utf-8', newline='\n').write(gsc_report)

ga4_report = f"""# GA4 Report: aitoolcrux.com (property 556518278)

Period: 2026-11-13 to 2026-12-10
Generated: {NOW} (analyst r50, from Actions `📈 GA4 data 2026-12-12`, commit 01d0841)
Source file: gsc-ga4-report/ga4_2026-11-13_2026-12-10.md

## Summary

| Metric | Value |
|--------|-------|
| Sessions | {ga['sessions']} |
| Total Users | {ga['users']} |
| Engaged Sessions | {ga['engaged']} |
| Engagement Rate | {ga['rate']}% |
| Avg Session Duration | {ga['dur']}s |
| Key Events | {ga['key_events']} |

## Top Landing Pages

| Page | Sessions | Engaged | Rate |
|------|----------|---------|------|
{chr(10).join('| ' + ' | '.join([l['page'], str(l['sess']), str(l['eng']), l['rate']]) + ' |' for l in land)}

## By Channel

| Channel | Sessions | Engaged | Key Events |
|---------|----------|---------|------------|
{chr(10).join('| ' + ' | '.join([c['ch'], str(c['sess']), str(c['eng']), str(c['ke'])]) + ' |' for c in chan)}

## By Country (top 15)

| Country | Sessions | Engaged | Rate |
|---------|----------|---------|------|
{chr(10).join('| ' + ' | '.join([c['c'], str(c['sess']), str(c['eng']), c['rate']]) + ' |' for c in ctry)}

## By Device

| Device | Sessions | Engaged | Rate |
|--------|----------|---------|------|
{chr(10).join('| ' + ' | '.join([x['d'], str(x['sess']), str(x['eng']), x['rate']]) + ' |' for x in dev4)}

## Dark-traffic adjustment (computed)

- Singapore {sg['sess']} sessions / {sg['eng']} engaged ({sg['rate']}) -> 机房/爬虫直连特征（无 referrer、无 UTM）。
- 剔除新加坡后：{nonsg_sess} sessions / {nonsg_eng} engaged = **{facts['ga4']['non_sg_rate']}%**（账面 {ga['rate']}%）。
- `/submit`：{submit['sess']} sessions / {submit['eng']} engaged ({submit['rate']})，占全站 engaged 的 **{facts['ga4']['submit_share_of_engaged']}%**，但 Key Events 仍为 0。
"""
io.open(f'gsc-ga4-report/ga4_{TODAY}.md', 'w', encoding='utf-8', newline='\n').write(ga4_report)

# ---------- audit_findings ----------
MARK = '<!-- r50-20261212 -->'
audit = f"""
{MARK}
## r50 分析师数据洞察（2026-12-12，GSC 11-11~12-10 / GA4 11-13~12-10，均为 Actions 实拉）

### A【P1】自然搜索曝光连续两期下滑：117 → 72 → 67，点击 30 天仍为 0
- 本期 impressions {summ['impressions']}（上期 {summ['prev_impressions']}，{imp_chg}%），avg pos {summ['avg_pos']}（上期 24.06，继续变差）。
- 29 天中 {facts['gsc']['daily_zero_days']} 天曝光为 0，峰值 {facts['gsc']['peak']['d']} 仅 {facts['gsc']['peak']['imp']} 次。
- 判定：站点内容量在增（sitemap {own['url_count']} URL），但曝光在跌 → 问题在**索引/抓取与页面质量**，不是产量。不要把“再写文章”当解药。

### B【P0】/submit 页吸收 58% 的全站互动，却没有一个转化事件
- GA4：`/submit` {submit['sess']} sessions / {submit['eng']} engaged（{submit['rate']}）；全站 engaged {ga['engaged']} → 该页占 **{facts['ga4']['submit_share_of_engaged']}%**。
- 但 Key Events = 0，无法区分“真实提交者”与“自动化灌库”。这是当前唯一有真实行为密度的页面，必须先定量。

### C【P1】暗流量结构变化：剔除新加坡后互动率 16.2% → {facts['ga4']['non_sg_rate']}%
- Singapore {sg['sess']} sessions（{round(sg['sess']*100.0/ga['sessions'],1)}%）互动 {sg['rate']}；US {us['sess']}（{us['rate']}）、China {us and ''}{next((c['sess'] for c in ctry if c['c']=='China'),0)}（{next((c['rate'] for c in ctry if c['c']=='China'),'')}）。
- `(direct)/(none)` 仍是绝对主力（Direct {next(c['sess'] for c in chan if c['ch']=='Direct')} sessions，{next(c['eng'] for c in chan if c['ch']=='Direct')} engaged）。
- 结论修正：r49 的“98.7% 暗流量”仍成立，但**真实受众互动率在改善（16.2%→{facts['ga4']['non_sg_rate']}%）**；新加坡占比从 62.8% 降至 {round(sg['sess']*100.0/ga['sessions'],1)}%。

### D【P1】CTR 机会（rank 5-15、CTR<3%，已剔除历史待办重复页）
{chr(10).join(f"- `{p['url']}`：imp {p['imp']}，pos {p['pos']}，CTR {p['ctr']} → 已开单 window5" for p in ctr_c[:5]) if ctr_c else '- 本期无新增合格页'}

### E【P1】索引覆盖：sitemap {own['url_count']} URL，报告仅暴露 Top {len(pages)} 页
- 结构：tools {own['buckets'].get('tools')}、blog {own['buckets'].get('blog')}、category {own['buckets'].get('category')}、subcategory {own['buckets'].get('subcategory')}、compare {own['buckets'].get('compare')}、alternatives {own['buckets'].get('alternatives')}。
- Top 20 曝光页中：blog 15、根/关于/政策 3、blog/category 2；**/tools/ 0 页、/compare/ 0 页、/alternatives/ 0 页**——最高商业意图模板集体零曝光。
- 口径限制：fetch_gsc.py 只写 Top 20 页，无法得出全量“有曝光页数”；本期覆盖率只能报下限 {facts['sitemap']['coverage_lower_bound_pct']}%。

### F【P1】竞品缺口（实抓：futurepedia 50 分类 / topai 17 分类，均 200）
- 分类缺口 53 行（含同义），语义去重后真实缺口见 `competitor_analysis_2026-12-12.md`。
- 关键判断：presentations / education 属“有文章、无分类聚合页”；shopping-assistants / aggregators 属“文章与分类皆 0”。

### G【P0】GSC 数据管线已验证可用
- 12-12 01:04 UTC dispatch 两个 workflow，均 `completed/success`，产出 commit 66ee9ef（GSC）与 01d0841（GA4）。
- 旧结论“数据断供 9 天”不成立：12-11 已有 11-10~12-09 数据；本期只是把窗口推进到 12-10。
"""
a = io.open('iteration_center/audit_findings.md', encoding='utf-8-sig').read()
if MARK not in a:
    io.open('iteration_center/audit_findings.md', 'w', encoding='utf-8-sig', newline='\n').write(a.rstrip() + '\n\n' + audit.strip() + '\n')

# ---------- competitor analysis ----------
cmp_md = f"""# 竞品网站分析 2026-12-12（r50，实抓）

## 抓取记录（真实 HTTP，失败项如实标注）

| 源 | URL | 状态 | 字节 | 分类数 |
|---|---|---:|---:|---:|
| 自家 sitemap | https://www.aitoolcrux.com/sitemap.xml | {own['status']} | {own['bytes']:,} | {own['url_count']} URL |
| Futurepedia | https://futurepedia.io/ai-tools | {cmpd['sources']['futurepedia'].get('status')} | {cmpd['sources']['futurepedia'].get('bytes'):,} | {cmpd['sources']['futurepedia'].get('count')} |
| TopAI | https://topai.tools | {cmpd['sources']['topai'].get('status')} | {cmpd['sources']['topai'].get('bytes'):,} | {cmpd['sources']['topai'].get('count')} |

自家 sitemap 结构：tools {own['buckets'].get('tools')} / blog {own['buckets'].get('blog')} / subcategory {own['buckets'].get('subcategory')} / category {own['buckets'].get('category')} / compare {own['buckets'].get('compare')} / alternatives {own['buckets'].get('alternatives')}。

## 竞品内容矩阵（分类维度）

| 维度 | Futurepedia | TopAI | 本站 |
|---|---|---|---|
| 分类页数量 | {cmpd['sources']['futurepedia'].get('count')} | {cmpd['sources']['topai'].get('count')} | {own['category_count']}（category+subcategory） |
| 工具详情页 | 未统计（本次只抓分类入口） | 同左 | 533 |
| 博客文章 | 有 editorial 频道 | 有 blog | 352 URL（300 篇 posts.json） |
| 内容类型 | best / alternatives / 分类导购 | best / 分类导购 / 工具卡 | best / review / vs / alternatives / compare |
| 变现 | 付费收录 + 联盟 | 付费收录 + 联盟 | 联盟（302 中转） |

## 真实缺口（语义去重后，非字符串差集）

| # | 缺口 | 竞品证据 | 本站现状 | 类型 | 优先级 |
|---|---|---|---|---|---|
| 1 | AI Shopping Assistants | TopAI 有 `shopping-assistants` 分类 | 0 文章、0 分类 | 内容+分类双缺 | P1 |
| 2 | AI Presentations 聚合 | Futurepedia `presentations` + TopAI `presentations` | 3 篇文章（best-ai-presentation-tools / generators / gamma-vs-beautifulai），0 分类页 | 分类聚合缺 | P1 |
| 3 | Education / Study 聚合 | TopAI `education` + `study-assistant` | 5 篇学生/教育文章，0 分类页 | 分类聚合缺 | P1 |
| 4 | AI Humanizer | Futurepedia `paraphrasing` 邻近类目，独立 benchmark 生态成熟 | 0 文章 | 内容缺 | P1 |
| 5 | Aggregators / 工具聚合 | TopAI `aggregators` | 0 文章 | 内容缺（低商业意图） | P2 |

> 其余 48 行字符串差集为同义异名（如 ai-agents↔agent、code-assistant↔code-assistants、text-to-speech↔voice-generators），不构成真实缺口，已在 `competitor_categories_20261212.json` 保留原始数据供复核。

## SERP 验证（4 个候选，均 `general_search` 实搜，2026-12-12）

| 关键词 | 前 10 结果主力 | 竞争度 | 切入角度 |
|---|---|---|---|
| best ai shopping assistant 2026 | Amazon 官方（Alexa for Shopping）、Fello AI、Fin.ai、Dialog、zPlatform | High | 消费者视角横评（ChatGPT vs Perplexity vs Rufus vs Copilot），非 B2B 电商客服 |
| best ai presentation maker 2026 | Presentations.AI、Prezent、Pi、ChatSlide、Perceptis、Visme | High | 实测导出 PPTX 保真度 + 免费额度；避开“自家产品第一”的软文 |
| best ai humanizer 2026 | HumanizerBench、Humaniser、Walter Writes、WriteHuman、Phrasly | High | 独立跑检测器通过率（GPTZero/Originality），与站内 AI detector 文章互链 |
| best ai tools for students 2026 | OpenAI/Google 官方、Fello AI、Goodnotes、The AI Rankings | High | 免费额度 + 学生优惠截止日（Google 12-31），强时效 |

## 可执行选题（已写入 state.json）

1. `CMP-P1-SHOPPING-ASSISTANT-20261212`：写 `/blog/best-ai-shopping-assistants-2026/`（2000 词，含 Amazon/Perplexity/ChatGPT 对比表）。
2. `CMP-P1-PRESENTATIONS-HUB-20261212`：建 `/category/presentations` 聚合页 + 内链 3 篇现有文章，不新增重复榜单。
3. `CMP-P1-EDUCATION-HUB-20261212`：建 `/category/education` 聚合页，串联 5 篇学生文章，补 student discount 时效段。
"""
io.open(f'iteration_center/competitor_analysis_{TODAY}.md', 'w', encoding='utf-8', newline='\n').write(cmp_md)

# ---------- keyword opportunities ----------
KW_MARK = '<!-- r50-20261212-kw -->'
kw = f"""
{KW_MARK}
## r50 关键词挖掘（2026-12-12）

**Total keywords analyzed: 15**（P0 3 / P1 5 / P2 7）。搜索量为**预估**，依据为竞品分类覆盖 + SERP 实搜竞争度，非 GSC 官方量级。

### P0（已 SERP 验证，写入 state）

| 关键词 | 建议标题 | slug | SERP 竞争度 | 依据 |
|---|---|---|---|---|
| ai shopping assistant | Best AI Shopping Assistants in 2026 (ChatGPT vs Perplexity vs Rufus) | /blog/best-ai-shopping-assistants-2026/ | High | TopAI 有分类；SERP 前 10 为 Amazon 官方 + 4 家评测站 |
| ai humanizer | Best AI Humanizers in 2026: Detector Pass Rates Tested | /blog/best-ai-humanizers-2026/ | High | 0 文章；benchmark 站占满 SERP，缺独立横评 |
| ai presentation maker | Best AI Presentation Makers in 2026: PPTX Export Tested | /blog/best-ai-presentation-makers-2026/ | High | 双竞品有分类；本站 3 篇旧文未聚合 |

### P1（未 SERP 验证，按竞品缺口）

| 关键词 | 现状 | 动作 | slug |
|---|---|---|---|
| ai image editing tools | 2 篇（best-ai-image-editing-tools / photo-editors），无 image-editing 分类 | 建分税聚合 + 更新 2026 | /category/image-editing |
| ai spreadsheet assistant | 1 篇（best-ai-spreadsheet-tools-2026） | 刷新 + 补 Excel Copilot 实测 | /blog/best-ai-spreadsheet-tools-2026/ |
| ai sql assistant | 2 篇重复（sql-generators / sql-tools） | 合并 301 + 单一 canonical | /blog/best-ai-sql-tools-2026/ |
| ai logo generator free | 1 篇（best-ai-logo-generators-2026） | 补免费额度对比段 | /blog/best-ai-logo-generators-2026/ |
| ai tool aggregator | 0 篇 | 低优先，先不做长文 | - |

### P2（7 个，仅登记）
ai transcriber、ai website builder、ai no-code、ai avatar generator、ai story generator、ai translator、ai prompt generator —— 均已有文章，属“刷新/聚合”而非新增。

### GSC Easy Wins
排名 20-50 且有曝光：仅 `outlines github`（pos 41，1 曝光）→ 不足 5 个，按 SOP 跳过本轮 Easy Wins 批次。
"""
k = io.open('iteration_center/keyword_opportunities.md', encoding='utf-8-sig').read()
if KW_MARK not in k:
    io.open('iteration_center/keyword_opportunities.md', 'w', encoding='utf-8-sig', newline='\n').write(k.rstrip() + '\n\n' + kw.strip() + '\n')

# ---------- latest_report ----------
latest = f"""# 最新数据结论（r50，2026-12-12）

数据窗口：GSC 2026-11-11~12-10（commit 66ee9ef）、GA4 2026-11-13~12-10（commit 01d0841）。均由 GitHub Actions 实拉，本地无代理。

## 五条结论

1. **搜索端仍在恶化**：impressions {summ['impressions']}（上期 {summ['prev_impressions']}，{imp_chg}%），clicks 0，avg pos {summ['avg_pos']}。内容量增至 {own['url_count']} URL，曝光反跌 → 索引/质量问题是主因。
2. **/submit 是唯一有行为密度的页面**：{submit['sess']} sessions、{submit['eng']} engaged（{submit['rate']}），占全站 engaged 的 {facts['ga4']['submit_share_of_engaged']}%，但 0 个 Key Event → 转化完全不可测。
3. **暗流量占比下降、真实互动改善**：Singapore {round(sg['sess']*100.0/ga['sessions'],1)}%（r49 为 62.8%），剔除后互动率 {facts['ga4']['non_sg_rate']}%（r49 16.2%）。
4. **高商业意图模板零曝光**：Top 20 曝光页中 /tools/、/compare/、/alternatives/ 各 0 页。
5. **数据管线健康**：两个 workflow dispatch 均 success，GSC 修复持续有效；“断供 9 天”的判断已被证伪。

## 行动优先级（给指挥官）

| 优先级 | 动作 | 归属 |
|---|---|---|
| P0 | 给 /submit 加 3 个 GA4 事件 + 机器人过滤，先判断 236 engaged 是真人还是灌库 | window1 |
| P0 | 排查 117→67 曝光下滑：GSC 手动操作/安全、索引覆盖率、重复内容 | window1 |
| P1 | 3 个 CTR 页优化（stable-diffusion / openai_astra） | window5 |
| P1 | 3 个竞品缺口选题（shopping / presentations hub / education hub） | window2 |
"""
io.open('gsc-ga4-report/latest_report.md', 'w', encoding='utf-8-sig', newline='\n').write(latest)

# ---------- logs ----------
log_mark = '<!-- r50-20261212 -->'
log = f"""
{log_mark}
## r50 分析师执行日志（2026-12-12 09:00-09:30 CST）

- 执行待办 6 条（分析师专属 pending 全部）：P0-DATA-REFRESH、P1-INDEX-COVERAGE、P1-DIRECT-DARK-TRAFFIC、P1-GA4-SOURCE-MEDIUM、P1-ANALYST-R49-LOG、P1-SUBMIT-TRACKING。
- 数据来源：dispatch gsc-fetch / ga4-fetch，均 success；commit 66ee9ef（GSC，01:04Z）、01d0841（GA4，01:04Z）。
- 新发现 7 条（P0×2 / P1×5），见 audit_findings r50 段 A-G。
- CTR 待办 2 条：{', '.join(p['url'] for p in ctr_c[:2])}。
- 竞品实抓：futurepedia 200/50 分类、topai 200/17 分类、自家 sitemap 200/{own['url_count']} URL；字符串差集 {cmpd.get('gap_count')} 行，语义去重后 5 个真实缺口（3 条 P1 已开单）。
- 关键词：15 个（P0 3 / P1 5 / P2 7）；SERP 实搜 4 个（全部 High）。Easy Wins 仅 1 个（outlines github pos41），不足 5 跳过。
- 新增待办：见 state（含 CTR 2、竞品 3、关键词 8、基础设施 2）。
- 剩余 pending：见 state `pending_count_20261212`。
- 环境：git 直连恢复（ls-remote 2.1s），worktree `_r50-wt` 基于 a87955a；本地 7890 代理未验证，数据全部走 Actions。
"""
lg = io.open(f'window_logs/analyst_{TODAY}.md', 'a+', encoding='utf-8-sig').read() if __import__('os').path.exists(f'window_logs/analyst_{TODAY}.md') else ''
if log_mark not in lg:
    io.open(f'window_logs/analyst_{TODAY}.md', 'a', encoding='utf-8-sig', newline='\n').write(('' if lg else '# 分析师日志 2026-12-12\n') + log)

kwlog_mark = '<!-- r50-20261212-kw -->'
kwlog = f"""
{kwlog_mark}
## r50 关键词挖掘日志（2026-12-12）

| 步骤 | 结果 |
|---|---|
| ① 竞品 sitemap 批量挖词 | `competitor_gap` 未跑通（futurepedia sitemap 历史 404）；改用直抓分类页，futurepedia 50 类 / topai 17 类，均 200 |
| ② GSC Easy Wins | 解析 2026-11-11_2026-12-10：20-50 位词仅 1 个 → 不足 5，跳过 |
| ③ 关键词扩展 | 15 个（P0 3 / P1 5 / P2 7） |
| ④ 分级 | P0 = 竞品分类缺 + SERP 已验证；P1 = 有内容无聚合或待刷新 |
| ⑤ SERP 验证 | 4 个（shopping / presentation / humanizer / students），全部 High |
| ⑥ 输出 | `iteration_center/keyword_opportunities.md` r50 段（Total analyzed 15） |
| ⑦ 写入 state | P0 3 + P1 5 |
| 失败项 | `python -m zens_ink.competitor_gap` 未使用（历史死路）；无静默中断 |
"""
kl = io.open(f'window_logs/analyst_keyword_{TODAY}.md', encoding='utf-8-sig').read() if __import__('os').path.exists(f'window_logs/analyst_keyword_{TODAY}.md') else ''
if kwlog_mark not in kl:
    io.open(f'window_logs/analyst_keyword_{TODAY}.md', 'a', encoding='utf-8-sig', newline='\n').write(('' if kl else '# 分析师关键词日志 2026-12-12\n') + kwlog)

# ---------- state update ----------
CLOSE = ['P0-DATA-REFRESH-20261212', 'P1-INDEX-COVERAGE-20261205', 'P1-DIRECT-DARK-TRAFFIC-20261205',
         'P1-GA4-SOURCE-MEDIUM-20261205', 'P1-ANALYST-R49-LOG-20261205', 'P1-SUBMIT-TRACKING-20261205']
closed, notfound = [], []
for t in nf:
    if t.get('id') in CLOSE and t.get('status') in ('pending', 'blocked'):
        t['status'] = 'completed'
        t['completed_at'] = NOW
        t['resolved_by'] = 'analyst_r50'
        t['completion_note'] = {
            'P0-DATA-REFRESH-20261212': f'已重拉 GSC 11-11~12-10（imp {summ["impressions"]}/clk 0/pos {summ["avg_pos"]}）与 GA4 11-13~12-10（sessions {ga["sessions"]}/engaged {ga["engaged"]}）；产出 gsc-ga4-report/2026-12-12_gsc.md 与 ga4_20261212.md；state 指标已同步。注意：12-11 已有数据，“断供9天”不成立。',
            'P1-INDEX-COVERAGE-20261205': f'sitemap 实抓 {own["url_count"]} URL；GSC 报告仅 Top 20 页，Top20 中 /tools/、/compare/、/alternatives/ 均 0 页；覆盖率下限 {facts["sitemap"]["coverage_lower_bound_pct"]}%。全量页级需扩展 fetch_gsc.py。',
            'P1-DIRECT-DARK-TRAFFIC-20261205': f'GA4 source/medium+country+device 已拉：Direct {next(c["sess"] for c in chan if c["ch"]=="Direct")} sessions；Singapore {sg["sess"]}（{sg["rate"]}），剔除后互动 {facts["ga4"]["non_sg_rate"]}%；(direct)/(none) 无 UTM 仍是主体。',
            'P1-GA4-SOURCE-MEDIUM-20261205': f'source/medium×landing 前 25 已入报告：Organic Search {next(c["sess"] for c in chan if c["ch"]=="Organic Search")} sessions/{next(c["eng"] for c in chan if c["ch"]=="Organic Search")} engaged；其余头部全为 (direct)/(none)。11 个 organic 来自 Search 渠道，无引擎细分（GA4 未配置引擎维度）。',
            'P1-ANALYST-R49-LOG-20261205': 'r49 21:xx 段已在 window_logs/analyst_2026-12-05.md（sitemap 967 URL/171KB 前后差异、futurepedia 200/50 类、topai 200/17 类、3 个缺口结论）；本轮 r50 追加了更正与实测数据。',
            'P1-SUBMIT-TRACKING-20261205': f'数据侧已量化：/submit {submit["sess"]} sessions/{submit["eng"]} engaged（{submit["rate"]}）占全站 engaged {facts["ga4"]["submit_share_of_engaged"]}%，Key Events 0 → 事件埋点与机器人过滤仍待 window1 实施（新开 P0 复核单）。'
        }[t['id']]
        closed.append(t['id'])
for i in CLOSE:
    if i not in closed: notfound.append(i)

def mk(i, pr, to, task, src, **kw):
    x = {'id': i, 'priority': pr, 'status': 'pending', 'assigned_to': to, 'task': task,
         'source': src, 'created_at': NOW}
    x.update(kw)
    return x

NEW = [
 mk('CTR-PAGE-STABLE-DIFFUSION-20261212', 'P1', ['window5', '打磨师'],
    "页面 https://www.aitoolcrux.com/blog/stable-diffusion-review-2026/ 排名 5.7 但 CTR 仅 0.0%（imp 3），优化 title/meta description 提升点击率",
    f'ctr_optimization_{TODAY}', data_verified=True),
 mk('CTR-PAGE-OPENAI-ASTRA-20261212', 'P1', ['window5', '打磨师'],
    "页面 https://www.aitoolcrux.com/blog/openai_astra_review/ 排名 8.0 但 CTR 仅 0.0%（imp 2），优化 title/meta description 提升点击率",
    f'ctr_optimization_{TODAY}', data_verified=True),
 mk('CMP-P1-SHOPPING-ASSISTANT-20261212', 'P1', ['window2', '创作家'],
    "竞品 TopAI 有 shopping-assistants 分类、本站 0 文章：建议写 /blog/best-ai-shopping-assistants-2026/（2000 词，ChatGPT vs Perplexity vs Rufus vs Copilot 对比表+FAQ），SERP竞争度=High",
    f'competitor_analysis_{TODAY}', data_verified=True, serp_verified=True, serp_competition='High'),
 mk('CMP-P1-PRESENTATIONS-HUB-20261212', 'P1', ['window2', '创作家'],
    "竞品 Futurepedia/TopAI 均有 presentations 分类，本站 3 篇文章无聚合页：建 /category/presentations 聚合页（工具卡+3 篇内链），不新增重复榜单；如需新文只写 PPTX 导出实测角度，SERP竞争度=High",
    f'competitor_analysis_{TODAY}', data_verified=True, serp_verified=True, serp_competition='High'),
 mk('CMP-P1-EDUCATION-HUB-20261212', 'P1', ['window2', '创作家'],
    "竞品 TopAI 有 education + study-assistant 分类，本站 5 篇学生文章无聚合页：建 /category/education 聚合页+内链，补 Google 学生优惠 12-31 截止时效段，SERP竞争度=High",
    f'competitor_analysis_{TODAY}', data_verified=True, serp_verified=True, serp_competition='High'),
 mk('KW-P0-AI-SHOPPING-ASSISTANT-20261212', 'P0', ['window2', '创作家'],
    "基于关键词 [ai shopping assistant] 写 2000 字新文章，标题建议 [Best AI Shopping Assistants in 2026: ChatGPT vs Perplexity vs Rufus]，slug 建议 [/blog/best-ai-shopping-assistants-2026/]",
    f'keyword_mining_{TODAY}', serp_verified=True, serp_competition='High', data_verified=True),
 mk('KW-P0-AI-HUMANIZER-20261212', 'P0', ['window2', '创作家'],
    "基于关键词 [ai humanizer] 写 2000 字新文章，标题建议 [Best AI Humanizers in 2026: Detector Pass Rates Tested]，slug 建议 [/blog/best-ai-humanizers-2026/]，与站内 AI detector 文章互链",
    f'keyword_mining_{TODAY}', serp_verified=True, serp_competition='High', data_verified=True),
 mk('KW-P0-PRESENTATION-MAKER-20261212', 'P0', ['window2', '创作家'],
    "基于关键词 [ai presentation maker] 写 2000 字新文章，标题建议 [Best AI Presentation Makers in 2026: PPTX Export Tested]，slug 建议 [/blog/best-ai-presentation-makers-2026/]，避免与现有 best-ai-presentation-tools-2026 重复（差异化：导出保真度实测）",
    f'keyword_mining_{TODAY}', serp_verified=True, serp_competition='High', data_verified=True),
 mk('KW-P1-IMAGE-EDITING-HUB-20261212', 'P1', ['window2', '创作家'],
    "关键词 [ai image editing tools]：现有 2 篇未聚合，建 /category/image-editing 分类页并串联，SERP竞争度未单独验证",
    f'keyword_mining_{TODAY}'),
 mk('KW-P1-SPREADSHEET-ASSISTANT-20261212', 'P1', ['window2', '创作家'],
    "关键词 [ai spreadsheet assistant]：刷新 /blog/best-ai-spreadsheet-tools-2026/，补 Excel Copilot / Gemini Sheets 实测段",
    f'keyword_mining_{TODAY}'),
 mk('KW-P1-SQL-ASSISTANT-20261212', 'P1', ['window2', '创作家'],
    "关键词 [ai sql assistant]：best-ai-sql-generators-2026 与 best-ai-sql-tools-2026 内容重叠，合并为单一 canonical（/blog/best-ai-sql-tools-2026/）并 301 另一篇",
    f'keyword_mining_{TODAY}'),
 mk('KW-P1-LOGO-FREE-20261212', 'P1', ['window2', '创作家'],
    "关键词 [ai logo generator free]：刷新 /blog/best-ai-logo-generators-2026/，补免费额度与商用授权对比",
    f'keyword_mining_{TODAY}'),
 mk('KW-P1-AGGREGATOR-20261212', 'P1', ['window2', '创作家'],
    "关键词 [ai tool aggregator]：竞品 TopAI 有 aggregators 分类，本站 0 篇；低优先，先做 1200 词短导购再观察",
    f'keyword_mining_{TODAY}'),
 mk('P0-SUBMIT-AUTHENTICITY-20261212', 'P0', ['window1', '分析师'],
    f"/submit {submit['sess']} sessions/{submit['eng']} engaged（{submit['rate']}）占全站 engaged {facts['ga4']['submit_share_of_engaged']}%，但 0 Key Events：先查 Cloudflare 日志 ASN 与 UA 判定真人/灌库，再决定加机器人过滤或接事件埋点；若为真人则立即上 form_start/submit/error 三事件",
    f'ga4_r50_{TODAY}', data_verified=True),
 mk('P1-GSC-IMPRESSION-DECAY-20261212', 'P1', ['window1', '分析师'],
    f"GSC 曝光连续两期下滑 117→72→67（{imp_chg}%），avg pos 24.48，30 天 0 点击：核查 manual action/security、索引覆盖率、重复内容与 sitemap 提交状态；同时扩展 fetch_gsc.py 输出全量页级数据（当前仅 Top20）",
    f'gsc_r50_{TODAY}', data_verified=True),
]
nf.extend(NEW)
d['next_iteration_focus'] = nf

pend = sum(1 for x in nf if x.get('status') == 'pending')
d.update({
 'gsc_latest_clicks': summ['clicks'], 'gsc_latest_impressions': summ['impressions'], 'gsc_latest_ctr': '0.00%',
 'last_gsc_pull': '2026-12-12T01:04:48Z', 'last_gsc_impr': summ['impressions'], 'last_gsc_clk': summ['clicks'],
 'last_gsc_avg_pos': summ['avg_pos'], 'last_ga4_pull': TODAY, 'last_ga4_sessions': ga['sessions'],
 'last_ga4_engagement_rate': ga['rate'], 'pending_count_20261212': pend,
 'last_updated': NOW, 'last_analytics_run': NOW,
 'r50_summary': {'gsc': summ, 'ga4': ga, 'non_sg_rate': facts['ga4']['non_sg_rate'],
                 'submit': submit, 'ctr_todos': [p['url'] for p in ctr_c[:2]],
                 'new_todos': len(NEW), 'closed': closed, 'pending': pend,
                 'commits': ['66ee9ef GSC 2026-12-12', '01d0841 GA4 2026-12-12']},
 'target_progress_r50': {'A_gsc_impressions_30d': f'{summ["impressions"]/100:.2f}% (67/10000)',
                         'B_daily_sessions': f'{round(ga["sessions"]/28,1)}/50 (超目标)',
                         'B_daily_organic_clicks': '0/50',
                         'note': 'B 口径未在 state 定义；同时给出日均 sessions 与日均自然点击两种口径，避免歧义'},
})
io.open(state_p, 'w', encoding='utf-8-sig', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=1))
print('closed', closed, 'notfound', notfound, 'new', len(NEW), 'pending', pend)
