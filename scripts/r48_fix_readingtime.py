# -*- utf-8 -*-
"""统一 readingTime 格式为 '<n> min'（仅修正与 wordCount 公式不一致的条目）"""
import io, json, os

os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
p = 'data/posts.json'
with io.open(p, 'r', encoding='utf-8-sig') as f:
    posts = json.load(f)

fixed = []
for x in posts:
    want = '%d min' % max(1, round(x.get('wordCount', 0) / 200))
    cur = str(x.get('readingTime', '')).strip()
    if cur != want:
        fixed.append((x['slug'], cur, want))
        x['readingTime'] = want

with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(posts, f, ensure_ascii=False, indent=2)

print('fixed=%d' % len(fixed))
for s, a, b in fixed[:10]:
    print('  %-42s %s -> %s' % (s, a, b))
raw = io.open(p, 'rb').read()
print('bytes=%d no_bom=%s' % (len(raw), raw[:3] != b'\xef\xbb\xbf'))
posts2 = json.loads(raw.decode('utf-8'))
bad = [x['slug'] for x in posts2 if str(x.get('readingTime', '')).strip() != '%d min' % max(1, round(x.get('wordCount', 0) / 200))]
print('residual_mismatch=%d total=%d' % (len(bad), len(posts2)))
