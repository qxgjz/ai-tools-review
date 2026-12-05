# -*- coding: utf-8 -*-
"""R48 按 H2 白名单删除模板扩写块。用法: python r48_trim_apply.py [--apply]"""
import io, json, re, os, sys
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
P = 'data/posts.json'
APPLY = '--apply' in sys.argv
d = json.load(io.open(P, encoding='utf-8'))
H2 = re.compile(r'^## .+$', re.M)
SIG = "rapidly evolving"

# 删除名单（前缀匹配，兼容标题语法变体）
DROP = [
    '## Introduction',
    '## Detailed Feature Analysis',
    '## Performance Testing and Benchmarks',
    '## Detailed Pricing and Value Analysis',
    '## Real-World Use Cases',
    '## Advanced Features and Hidden Capabilities',
    '## Industry Trends and Market',
    '## Expert Insights and Professional Perspectives',
    '## Detailed Comparison with Leading Alternatives',
    '## Future Outlook and What to Expect',
    '## Deep Dive',
    '## User Experience and Interface Design',
    '## Understanding the AI Tools Landscape',
]


def split_blocks(c):
    """返回 (preamble, [(title, text)])"""
    idx = [(m.start(), m.group(0).strip()) for m in H2.finditer(c)]
    if not idx:
        return c, []
    pre = c[:idx[0][0]]
    bs = []
    for k, (s, t) in enumerate(idx):
        e = idx[k + 1][0] if k + 1 < len(idx) else len(c)
        bs.append((t, c[s:e]))
    return pre, bs


def is_drop(t):
    if t.startswith('## Deep Dive') and 'Detailed analysis' not in t and 'SixDimension' not in t and 'Six-Dimension' not in t:
        return False
    return any(t.startswith(x) for x in DROP)


def dedupe(bs):
    """同标题块只保留最长文本，位置取首次出现"""
    best, order = {}, []
    for t, txt in bs:
        k = t.strip().lower()
        if k not in best:
            best[k] = (t, txt)
            order.append(k)
        elif len(txt) > len(best[k][1]):
            best[k] = (t, txt)
    return [(best[k][0], best[k][1]) for k in order]


rows = []
changed = 0
for p in d:
    c = p['content']
    i = c.find('## Introduction')
    if i < 0 or SIG not in c[i:]:
        continue
    pre, bs = split_blocks(c)
    keep = dedupe([b for b in bs if not is_drop(b[0])])
    drop = [b for b in bs if is_drop(b[0])]
    if not drop:
        continue
    newc = pre + ''.join(t for _, t in keep)
    newc = re.sub(r'\n{4,}', '\n\n\n', newc)
    # 安全检查：必须仍有 FAQ 或 Verdict 或 Conclusion 之一，且 >=4000 字符
    has_core = any(('FAQ' in t) or ('Verdict' in t) or ('Conclusion' in t) or ('Key Takeaways' in t) for t, _ in keep)
    rows.append((p['slug'], len(c), len(newc), len(drop), has_core, [t for t, _ in keep][:8]))
    if APPLY and has_core and len(newc) >= 4000:
        p['content'] = newc
        changed += 1

print('APPLY=%s' % APPLY)
print('%-46s %8s %8s %3s %5s' % ('slug', 'before', 'after', 'del', 'core'))
for sl, b, a, n, hc, ks in rows:
    print('%-46s %8d %8d %3d %5s' % (sl[:46], b, a, n, hc))
    print('      keep:', ' / '.join(x[:38] for x in ks))
print('\narticles=%d changed=%d' % (len(rows), changed))
if APPLY:
    with io.open(P, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    raw = io.open(P, 'rb').read()
    json.loads(raw.decode('utf-8'))
    print('saved bytes=%d bom=%s strict_utf8_ok' % (len(raw), raw.startswith(b'\xef\xbb\xbf')))
