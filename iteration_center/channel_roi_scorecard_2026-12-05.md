# 零预算渠道 ROI 记分卡（baseline 2026-12-05）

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
| Sessions(28d) | 4808 | ≈1,787 |
| Engaged | 303 | ≈289 |
| 互动率 | 6.3% | ≈16.2% |
| Key Events | 0 | 0 |

## 3. 裁决规则

- 连续 2 周：0 点击且 0 注册 → 停投。
- 单渠道 ≥1 key event/周 → 加投 1h。
- 所有外链必须带 `utm_source/medium/campaign`，否则不计入记分卡。

## 4. 待补

- [ ] GA4 配置 key events：affiliate_click、submit_start、submit_success、newsletter_signup
- [ ] 排除新加坡机房流量（filter 或 segment）
- [ ] window2 回填各渠道实际工时
