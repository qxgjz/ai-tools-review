# -*- coding: utf-8 -*-
import io
p = 'iteration_center/audit_findings.md'
s = io.open(p, encoding='utf-8-sig').read()
start = s.find('### D【P1】CTR 机会')
end = s.find('### E【P1】', start)
assert start > 0 and end > start, (start, end)
new = """### D【P1】CTR 机会（rank 5-15、CTR<3%）
- 本期新开单 2 条：`/blog/stable-diffusion-review-2026/`（imp 3，pos 5.7）、`/blog/openai_astra_review/`（imp 2，pos 8.0），均 CTR 0.0% → window5。
- `/blog/microsoft-365-copilot-review-2026/`（imp 5，pos 6.4）已于 2026-12-05 完成 title/meta 优化，**不重复开单**；2 周后若 CTR 仍 0，需复查是否为排名位置问题。
- 其余候选（video-editors imp1/pos8.0、paid-ai-tools imp1/pos10.0、notion-ai imp1/pos7.0、gemini imp1/pos9.0、category 页 imp1）曝光 ≤1，证据量不足，留观察。

"""
s = s[:start] + new + s[end:]
io.open(p, 'w', encoding='utf-8-sig', newline='\n').write(s)

p2 = 'window_logs/analyst_2026-12-12.md'
s2 = io.open(p2, encoding='utf-8-sig').read()
o2 = '- CTR 待办 2 条：/blog/microsoft-365-copilot-review-2026/, /blog/stable-diffusion-review-2026/。'
n2 = '- CTR 待办 2 条：/blog/stable-diffusion-review-2026/（imp3 pos5.7）、/blog/openai_astra_review/（imp2 pos8.0）；copilot-review 已于 12-05 完成，未重复开单。'
assert o2 in s2
io.open(p2, 'w', encoding='utf-8-sig', newline='\n').write(s2.replace(o2, n2))
print('fixed audit D and log line')
