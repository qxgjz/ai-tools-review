# 分析师关键词日志 2026-12-12

<!-- r50-20261212-kw -->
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
