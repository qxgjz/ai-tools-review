# -*- coding: utf-8 -*-
import io,json,os
base=r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review'; os.chdir(base)
raw=open('data/posts.json','rb').read()
print('BOM' if raw[:3]==b'\xef\xbb\xbf' else 'NO BOM', len(raw))
d=json.loads(raw.decode('utf-8-sig'))
io.open('data/posts.json','w',encoding='utf-8',newline='\n').write(json.dumps(d,ensure_ascii=False,indent=2))
raw2=open('data/posts.json','rb').read()
print('after:', 'BOM' if raw2[:3]==b'\xef\xbb\xbf' else 'NO BOM', 'TOTAL', len(d))
print('KEYS', list(d[0].keys()))
