# analyst 关键词挖掘日志 2026-12-05（r46）

| 步骤 | 执行 | 结果 |
|---|---|---|
| ① 竞品 sitemap 挖词 | 直连抓 aitoolcrux / futurepedia / topai | aitoolcrux 200(169,180B)、futurepedia 200(16,524B,101 locs)、topai **404** |
| ② futurepedia 分类补抓 | GET /ai-tools | 200 / 248,296B / 50 分类（剔除噪声 '3'） |
| ③ topai 分类补抓 | GET 首页 | 200 / 152,691B / 17 分类 |
| ④ GSC Easy Wins | fetch_gsc.py | **失败**（ProxyError 10061），0 条，未编造 |
| ⑤ 关键词扩展 | 竞品分类映射 + 长尾疑问词构造 | 15 个（P0 3 / P1 8 / P2 4） |
| ⑥ SERP 验证（P0） | general_search × 3 | 3/3 完成，全部 High（厂商自营 + 测评站饱和） |
| ⑦ 写 state.json | Python | P0 3 条写入，serp_verified=true |
| ⑧ 报告 | keyword_opportunities.md / competitor_analysis_2026-12-05.md | 已落盘 |

- 挖词 15 个：P0 3 / P1 8 / P2 4
- 竞品缺口：完全 3 / 薄弱 10
- SERP 验证 3 个（P0 全覆盖）
- 搜索量口径：**全部为预估**，依据=竞品分类存在性 + SERP 首页密度，非 GSC 实测

## r48 挖词（2026-12-05）

| 步骤 | 结果 |
|---|---|
| GSC 全量 queries | 7 个（实读 gsc_deep_20261205.json） |
| Easy Wins 20-50 位 | 0 个（不足 5 跳过，如实记录） |
| 长尾扩展 | 从 7 个真实查询衍生 9 个候选 |
| SERP 验证 | 3 个（open source agent runtime / AI tutor / milvus UI），全 High |
| 产出 | P0 2 + P1 5 |
| 失败步骤 | 15:12 GSC 重拉失败（7890 拒绝），不影响已有数据 |

## r49（2026-12-05 21:30 CST） 关键词轮次

- 挖词 **8** 个：P0 3 / P1 5（P2 0）。
- SERP 实搜验证 **3** 个 P0：remove.bg alternative 2026（High）、ai headshot generator linkedin（High）、ai room design free（High）。
- 依据：GSC 7 查询（agent runtime 12、open source 54、ai programing 67、elia ai 75、milbus 81、programing ai 91、tutor gpt 68）+ sitemap 967 URL 实抓 + futurepedia 同日快照 51 分类。
- Easy Wins：agent runtime open source（pos54）已开单；ai programing（pos67）转 P1 拼写变体。
- 失败记录：21:10 futurepedia 重抓超时、topai 403、zens_ink competitor_gap 对 futurepedia sitemap 返回 0 页（已知死路）；未编造搜索量。
- 写入 state：P0 3 条（serp_verified=true）+ P1 5 条。

