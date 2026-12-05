# -*- coding: utf-8 -*-
import io, json, os, re
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
BAD_END = {'vs','and','or','for','the','a','an','with','to','of','in','on','from','that','which','is','are','&','-',':','|','by','as','at','find'}
for p in d:
    e = p['excerpt']; n = len(e)
    last = e.split()[-1].lower().strip('.,;:!?') if e.split() else ''
    rs = []
    if n > 155: rs.append('len>155')
    if n < 110: rs.append('len<110')
    if last in BAD_END: rs.append('tail=' + last)
    if re.search(r'\.{2,}$|…$', e): rs.append('ellipsis')
    if 'Quick Answer' in e: rs.append('qa_prefix')
    if rs: print(p['slug'], n, rs, '|', e[-70:])
