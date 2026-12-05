# -*- coding: utf-8 -*-
"""R48 修复 posts.json BOM（读 utf-8-sig / 写 utf-8 无 BOM，newline='\n'）"""
import io, json
P = r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review\data\posts.json'
raw = io.open(P, 'rb').read()
had = raw.startswith(b'\xef\xbb\xbf')
d = json.loads(raw.decode('utf-8-sig'))
with io.open(P, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
# 回读严格校验
raw2 = io.open(P, 'rb').read()
print('had_bom=%s now_bom=%s posts=%d bytes=%d' % (had, raw2.startswith(b'\xef\xbb\xbf'), len(d), len(raw2)))
json.loads(raw2.decode('utf-8'))   # 严格 utf-8 必须通过
print('strict_utf8_ok')
