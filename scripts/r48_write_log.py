# -*- utf-8 -*-
"""R48 追加日志到 polisher_2026-12-05.md"""
import io, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
P = 'iteration_center/window_logs/polisher_2026-12-05.md'
txt = io.open(P, encoding='utf-8').read()

BODY = r'''

---

# R48（2026-12-05 晚场）

## 1. 起点与阻塞

| 项 | 结果 |
|---|---|
| state 读取 | 首次 `json.load` 报 `Unexpected UTF-8 BOM` |
| 根因 | `scripts/analyst_r46_main.py` / `r46b_fix.py` / `r47_apply.py` / `r48_apply.py` 的 `save()` 用 `encoding='utf-8-sig'` 写 state.json；analyst R48 于 15:20 刚跑过 |
| 修复 | `scripts/r48_fix_bom.py`：`utf-8-sig` 容错读 → `utf-8` 无 BOM + `newline='\n'` 写 |
| 回读 | `had_bom=True now_bom=False posts=294 strict_utf8_ok`（R47 为 291 篇，其他窗口新增 3 篇） |

## 2. P0 模板段识别（客观证据）

`r48_h2_audit.py` 报 33 篇候选，H2 标题跨文章高度一致：Introduction 33、Detailed Feature Analysis 33、Performance Testing 33、Detailed Pricing 33、Real-World Use Cases 32、Advanced Features 31、Industry Trends 31、Expert Insights 31。

`r48_block_similarity.py` 计算同标题块跨文章 5-gram Jaccard 中位数：

| 模板块 | 中位相似度 |
|---|---|
| Industry Trends | 0.907 |
| Advanced Features | 0.897 |
| Expert Insights | 0.858 |
| Detailed Pricing | 0.850 |
| Performance Testing | 0.849 |
| Detailed Feature Analysis | 0.838 |
| Introduction | 0.821 |
| Real-World Use Cases | 0.821 |
| Future Outlook | 0.816 |
| Detailed Comparison | 0.726 |
| Deep Dive | 0.665 |
| **价值块** Pricing Plans / How It Compares / Top Alternatives / FAQ / Key Takeaways / Final Verdict / Pros and Cons | **0.000–0.012** |

抽样确认逐字模板只替换工具名：Creatium 与 Cursor 的 "Detailed Feature Analysis" 首段除工具名完全相同；Cursor 的 "Real-World Use Cases" 里写的是 "Content Marketing Agency Workflow"（虚构案例）。

## 3. 删除实施

- `r48_trim_apply.py`：13 个模板块标题前缀匹配删除；`## Deep Dive` 加例外避免误删 `Deep Dive: Our Detailed analysis` / `Six-Dimension`；同标题重复块保留最长文本；安全门要求保留块含 FAQ/Verdict/Conclusion/Key Takeaways 之一且新长度 ≥4000 字符。
- dry-run 33 篇全过；`--apply` 后 `articles=33 changed=33 saved bytes=6727014 bom=False`。样例：creatium 91019→25495、cursor 90353→28938、notion 103326→41908。
- HTML 正文漏网 2 篇：`stable-diffusion-review-2026`（108709）、`replit-review-2026`（84972）正文用 `<h2>` 而非 `## `（全库 HTML-dominant 仅这 2 篇）。`r48_finalize_content.py` 按区间合并删除（先合并重叠 cuts 再拼接，避免重复拼接），结果 108709→48189、84972→24451。
- 同批：全库压缩多余空行 140 篇；重算 wordCount/readingTime 254 篇（`max(1, round(words/200))`，格式 `'%d min'`）。
- 终态：`saved bytes=6606511 bom=False strict_utf8_ok`，posts.json 8.64MB→6.6MB。

## 4. 复验

| 检查 | 口径 | 结果 |
|---|---|---|
| 模板残留 | `r48_verify_trim.py` 特征串扫描 | `residual_template_sig=0` |
| 连续空行 | `\n{4,}` | `quote_4nl=0` |
| 字数一致性 | wordCount vs 正文实算 | `wordCount_mismatch=0` |
| 质量分 | zens-ink content_qc（喂 front-matter） | **294 篇 LOW<70 = 0** |
| TLDR 缺口 | — | `no_tldr=136`（历史遗留，非本轮范围） |

## 5. 可读性（口径修正，未达标如实记录）

旧脚本把 Markdown 表格整块当作一个"句子"（kling 的 `## Score Breakdown by Dimension` 表格 701 词 = 1 句），ASL 被打爆、Flesch 出现负值。

`r48_flesch.py` 重写口径：剔除代码块/HTML/链接/URL/表格行/标题/列表后计分。

| 指标 | 值 |
|---|---|
| N | 294 |
| min / p25 / **median** / p75 / max | 26.7 / 41.9 / **47.1** / 52.0 / 71.1 |
| <50 篇数 | 196（67%） |
| ASL 中位数 | 20.9 |

最低 8 篇：ai-coding-tools-comparison 26.7、microsoft-365-copilot 26.8、tabnine 30.5、replit 31.8、stable-diffusion 32.1、midjourney-vs-dall-e-3 32.2、notion-ai 32.2、kling 32.4。

**自动拆句方案已否决**：`r48_split_long.py` 修复 HTML 注释误拆后，dry-run 增益微弱且产生语法破损残句（样例 "How it compares to alternatives so you can decide whether it is worth it."）。判定不值得上生产，**Flesch>50 未达标，不宣称达标**。根因是专业术语（"observability"、"orchestration"）音节密度，非模板段造成。

## 6. CTR 待办闭环

### 6.1 页面级（6 条，全部落在 SOP 区间）

| 待办 | 页面 | title 字符 | desc 字符 |
|---|---|---|---|
| CTR-PAGE-ABOUT-20261027 | /about/ | 50 | 142 |
| CTR-PAGE-METHODOLOGY-20261205 | /methodology/ | 54 | 142 |
| CTR-PAGE-RANKING-20261205 | /ranking/ | 50 | 132 |
| CTR-PAGE-BEST-AI-CHATBOTS-20261205 | best-ai-chatbots-2026 | 57 | 149 |
| CTR-PAGE-COPILOT-REVIEW-20261205 | microsoft-365-copilot-review-2026 | 54 | 144 |
| CTR-PAGE-OPENAI-ASTRA-20261205 | openai_astra_review | 57 | 123 |

about 原 49 字符（差 1），改为 "About AIToolCrux: How We Test 291 AI Tools in 2026"。astra 判定无需再改：imp=2 样本噪声，title 已含价格/对比/疑问钩子。

### 6.2 模板级（83 页，新发现根因）

`app/category/[slug]/page.tsx` 与 `app/subcategory/[slug]/page.tsx` 的 `generateMetadata` 存在三个系统问题：

| 问题 | 原实现 | 影响 |
|---|---|---|
| 品牌后缀 | `` `...| AIToolCrux` `` | 白占 12 字符，挤压关键词 |
| 语法冗余 | `${sub.name} AI Tools`（name 本身以 "AI " 开头） | 生成 "AI Voice Generators AI Tools"、"Writing Tools AI Tools" |
| desc 硬切 | `slice(0, 160)` | 超出 SOP 155 上限且切断句子 |

改法：去品牌后缀、按名称长度自适应后缀（`& Tested` / `, Hands-On Tested`）、`/tools?$/` 名称不再叠加 Tools、desc 优先 155 内完整句。

`r48_meta_sim.py` 模拟验证：**14 主分类 + 69 子分类 = 83 页，title 全部 50-60、desc 全部 120-155，FAIL=0**。

样例：
- `Best Chat Assistants AI Tools 2026: Top 18 Rated & Tested`（57）
- `Best Search AI Tools 2026: Top 5 Rated, Hands-On Tested`（55）
- `Best Code Review Tools 2026: Top 1 Rated, Hands-On Tested`（58）

### 6.3 未处理（保持 pending，不假完成）

`/blog/` 系列 8 条（ai-policy、coding-tools、comparison-tools、guide、marketing-tools、meeting-assistants、observability、productivity）、`CTR-PAGE-HOMEPAGE-20261102`、3 条 CTR-QUERY、`KW-P1-MILVUS`、`KW-P1-CATEGORY-CODE`（模板只解决 title，内容补强未做）。

## 7. 类型检查

`npx tsc --noEmit` → `exit=0`，输出为空（1 行空）。改动的 4 个页面文件均通过。

## 8. 脚本

`r48_fix_bom.py`、`r48_h2_audit.py`、`r48_sample_blocks.py`、`r48_block_similarity.py`、`r48_trim_apply.py`、`r48_verify_trim.py`、`r48_diag_residual.py`、`r48_diag_html.py`、`r48_finalize_content.py`、`r48_diag_sent.py`、`r48_flesch.py`、`r48_split_long.py`（已否决）、`r48_ctr_verify.py`、`r48_ctr_batch.py`、`r48_cat_meta.py`、`r48_meta_sim.py`、`r48_state_list.py`、`r48_state_close.py`

## 9. state 写回

| 项 | 值 |
|---|---|
| 关闭待办 | 7 条：`P0-CONTENT-TEMPLATE-EXPANSION-20261205`、`CTR-PAGE-ABOUT-20261027`、`CTR-PAGE-METHODOLOGY-20261205`、`CTR-PAGE-RANKING-20261205`、`CTR-PAGE-BEST-AI-CHATBOTS-20261205`、`CTR-PAGE-COPILOT-REVIEW-20261205`、`CTR-PAGE-OPENAI-ASTRA-20261205` |
| 新增完成记录 | `POLISH-R48-20261205` |
| current_round | 80 → 81 |
| 写回格式 | utf-8 无 BOM，1,375,023 bytes，`json.load` 回读通过 |
| 备份 | `iteration_center/state.json.bak_polisher_20261205` |

## 10. ego-browser

按 SOP 检查：`ego-browser` / `ego` 均不在 PATH；`C:\Users\通明街\ego` 仅为历史产物目录（design-r5/r6、shots72、*.mjs），无 CLI 入口。未执行 `npx skills add citrolabs/ego-lite`（需网络与 Agent 重启，本轮无法生效）。

因此**本轮未做浏览器实抓**，线上渲染核验缺失；metadata 核验改用代码侧单一来源（`posts.json` title/excerpt + `page.tsx` metadata，R47 已确认 `generateMetadata` 只读取这两项）。**如实记录，不伪造浏览器证据。**

## 11. 遗留（明确未完成）

| 项 | 状态 | 说明 |
|---|---|---|
| Flesch>50 | 未达标 | 294 篇中 196 篇 <50，中位 47.1；自动拆句已否决，需人工改写或接受现状 |
| `/blog/` 8 条 CTR 待办 | pending | 分类页模板不覆盖 `/blog/` 文章页 |
| `CTR-PAGE-HOMEPAGE-20261102` | pending | 首页 metadata 未改 |
| 空子分类 | 发现 | 69 子分类中 32 个 toolCount=0（46%），属索引质量问题，需 noindex 决策（不属于打磨师单方权限） |
| ego-browser | 不可用 | 见第 10 节 |
'''

io.open(P, 'a', encoding='utf-8', newline='\n').write(BODY)
s = io.open(P, encoding='utf-8').read()
print('log bytes=%d, heads=%d' % (len(s), s.count('\n## ')))
print('tail:', s[-200:].replace('\n', ' | '))
