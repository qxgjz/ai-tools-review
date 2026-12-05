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
