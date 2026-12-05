# -*- utf-8 -*-
"""R48 补记 2：readingTime 归一 + 终态记录"""
import io, json, os

os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')

LOG_ADD = """
## 13. readingTime 归一（终态补修）

远端回读校验发现 40 篇 `readingTime` 与 `wordCount` 公式不一致（旧格式 `'11 min read'`、纯数字 `12`）。统一为 `<n> min`，公式 `max(1, round(wordCount/200))`。

| 项 | 值 |
|---|---|
| 修正条数 | 40（总 294 篇，残留不一致 0） |
| 典型差异 | `best-ai-podcast-tools-2026` 11 min read→11 min；`chatgpt-vs-claude-2026-comparison` 12→10 min；`suno-alternatives` 8 min read→11 min（按字数重算） |
| diff 规模 | 41 insertions / 40 deletions（仅 readingTime 行） |
| 文件 | 6,606,555 bytes，无 BOM，strict UTF-8，`json.load` 回读通过 |
| 脚本 | `scripts/r48_fix_readingtime.py` |

说明：`suno-alternatives` 由 8 min read 改 11 min 是因为该篇 wordCount=2235 而旧标签未随正文更新；以字数为准。
"""

p = 'iteration_center/window_logs/polisher_2026-12-05.md'
s0 = os.path.getsize(p)
with io.open(p, 'a', encoding='utf-8', newline='\n') as f:
    f.write(LOG_ADD)
print('log: %d -> %d' % (s0, os.path.getsize(p)))

sp = 'iteration_center/state.json'
with io.open(sp, 'r', encoding='utf-8-sig') as f:
    st = json.load(f)
rs = st.setdefault('r48_summary', {}).setdefault('polisher', {})
rs['readingtime_fixed'] = 40
rs['readingtime_residual_mismatch'] = 0
rs['final_verify'] = 'origin/main 回读：posts=294, template_sig=0, content_lt3000=0, state round=81, 7/7 待办 completed, about/methodology title-desc 达标'
with io.open(sp, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(st, f, ensure_ascii=False, indent=2)
print('state: %d bytes' % os.path.getsize(sp))
json.load(io.open(sp, encoding='utf-8'))
print('state reread ok')
