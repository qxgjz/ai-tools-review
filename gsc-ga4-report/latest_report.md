# 最新数据结论（r50，2026-12-12）

数据窗口：GSC 2026-11-11~12-10（commit 66ee9ef）、GA4 2026-11-13~12-10（commit 01d0841）。均由 GitHub Actions 实拉，本地无代理。

## 五条结论

1. **搜索端仍在恶化**：impressions 67（上期 117，-42.7%），clicks 0，avg pos 24.48。内容量增至 971 URL，曝光反跌 → 索引/质量问题是主因。
2. **/submit 是唯一有行为密度的页面**：357 sessions、236 engaged（66.1%），占全站 engaged 的 58.1%，但 0 个 Key Event → 转化完全不可测。
3. **暗流量占比下降、真实互动改善**：Singapore 62.6%（r49 为 62.8%），剔除后互动率 23.7%（r49 16.2%）。
4. **高商业意图模板零曝光**：Top 20 曝光页中 /tools/、/compare/、/alternatives/ 各 0 页。
5. **数据管线健康**：两个 workflow dispatch 均 success，GSC 修复持续有效；“断供 9 天”的判断已被证伪。

## 行动优先级（给指挥官）

| 优先级 | 动作 | 归属 |
|---|---|---|
| P0 | 给 /submit 加 3 个 GA4 事件 + 机器人过滤，先判断 236 engaged 是真人还是灌库 | window1 |
| P0 | 排查 117→67 曝光下滑：GSC 手动操作/安全、索引覆盖率、重复内容 | window1 |
| P1 | 3 个 CTR 页优化（stable-diffusion / openai_astra） | window5 |
| P1 | 3 个竞品缺口选题（shopping / presentations hub / education hub） | window2 |
