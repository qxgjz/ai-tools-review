# -*- coding: utf-8 -*-
"""R48 句子诊断：列出 Flesch 最低文章的 Top 长句，识别是否表格/列表污染"""
import io, json, re, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
d = json.load(io.open('data/posts.json', encoding='utf-8'))
for sl in ['microsoft-365-copilot-review-2026', 'kling-review-2026']:
    p = next(x for x in d if x['slug'] == sl)
    c = re.sub(r'<[^>]+>', ' ', p['content'])
    sents = [s.strip() for s in re.split(r'[.!?]+(?=\s)', c) if len(s.strip()) > 3]
    lens = sorted(((len(re.findall(r"[A-Za-z][A-Za-z'-]*", s)), s) for s in sents), reverse=True)
    print('\n=====', sl, 'len', len(p['content']), 'sents', len(sents), 'words', len(re.findall(r"[A-Za-z][A-Za-z'-]*", c)))
    for n, s in lens[:6]:
        print('  [%d words] %s' % (n, s[:220].replace('\n', ' | ')))
    tbl = c.count('|')
    print('  pipe_chars=%d  code_fence=%d  bullets=%d' % (tbl, c.count('```'), len(re.findall(r'^\s*[-*] ', c, re.M))))
