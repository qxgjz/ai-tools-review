# 竞品网站分析 2026-12-12（r50，实抓）

## 抓取记录（真实 HTTP，失败项如实标注）

| 源 | URL | 状态 | 字节 | 分类数 |
|---|---|---:|---:|---:|
| 自家 sitemap | https://www.aitoolcrux.com/sitemap.xml | 200 | 171,260 | 971 URL |
| Futurepedia | https://futurepedia.io/ai-tools | 200 | 248,850 | 50 |
| TopAI | https://topai.tools | 200 | 142,365 | 17 |

自家 sitemap 结构：tools 533 / blog 352 / subcategory 37 / category 17 / compare 11 / alternatives 9。

## 竞品内容矩阵（分类维度）

| 维度 | Futurepedia | TopAI | 本站 |
|---|---|---|---|
| 分类页数量 | 50 | 17 | 53（category+subcategory） |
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
