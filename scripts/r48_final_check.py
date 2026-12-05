# -*- utf-8 -*-
"""R48 终态校验：直接从远端提交对象（origin/main=7481b3b）读取内容核对"""
import io, json, os, subprocess, sys

os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')


def git_show(path):
    p = subprocess.run(['git', 'cat-file', '-p', 'origin/main:' + path], capture_output=True)
    assert p.returncode == 0, (path, p.stderr[:200])
    return p.stdout


head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
remote = subprocess.run(['git', 'rev-parse', 'origin/main'], capture_output=True, text=True).stdout.strip()
print('HEAD=%s origin/main=%s same=%s' % (head[:7], remote[:7], head == remote))

# 1) state.json
raw = git_show('iteration_center/state.json')
st = json.loads(raw.decode('utf-8'))
IDS = ['P0-CONTENT-TEMPLATE-EXPANSION-20261205', 'CTR-PAGE-ABOUT-20261027', 'CTR-PAGE-METHODOLOGY-20261205',
       'CTR-PAGE-RANKING-20261205', 'CTR-PAGE-BEST-AI-CHATBOTS-20261205', 'CTR-PAGE-COPILOT-REVIEW-20261205',
       'CTR-PAGE-OPENAI-ASTRA-20261205']
by_id = {}
for key in ('current_todo', 'completed_todo', 'archived_todos', 'next_iteration_focus'):
    for t in st.get(key, []):
        if isinstance(t, dict) and t.get('id') in IDS:
            by_id[t['id']] = t
closed = [i for i in IDS if by_id.get(i, {}).get('status') == 'completed']
print('state: round=%s bytes=%d utf8_ok no_bom=%s' % (st.get('current_round'), len(raw), raw[:3] != b'\xef\xbb\xbf'))
print('closed_today=%d/%d %s' % (len(closed), len(IDS), closed))
print('push_commit recorded=%s' % st['r48_summary']['polisher'].get('push_commit'))

# 2) posts.json
raw = git_show('data/posts.json')
posts = json.loads(raw.decode('utf-8'))
print('posts: total=%d bytes=%d no_bom=%s' % (len(posts), len(raw), raw[:3] != b'\xef\xbb\xbf'))
sig = ['## Introduction', '## Detailed Feature Analysis', '## Performance Testing',
       '## Detailed Pricing', '## Expert Insights', '## Industry Trends', '## Future Outlook']
hit = [p['slug'] for p in posts if sum(p['content'].count(s) for s in sig) >= 2]
print('residual template_sig_posts=%d %s' % (len(hit), hit[:5]))
tiny = [p['slug'] for p in posts if len(p['content']) < 3000]
print('content_lt3000=%d' % len(tiny))
wc_bad = [p['slug'] for p in posts if str(p.get('readingTime', '')).strip() != '%d min' % max(1, round(p.get('wordCount', 0) / 200))]
print('readingTime_mismatch=%d' % len(wc_bad))

# 3) log
log = git_show('iteration_center/window_logs/polisher_2026-12-05.md').decode('utf-8')
print('log: bytes=%d has_section12=%s has_commit=%s' % (len(log), '## 12.' in log, 'fbc2485' in log))

# 4) page metadata（从远端页面文件抽 title/description 字符串长度）
import re
for f in ['app/about/page.tsx', 'app/methodology/page.tsx']:
    src = git_show(f).decode('utf-8')
    t = re.search(r"title:\s*'([^']+)'", src)
    d = re.search(r"description:\s*'([^']+)'", src)
    print('%s title=%s(%d) desc=%d' % (f, t.group(1) if t else '?', len(t.group(1)) if t else 0, len(d.group(1)) if d else 0))

ok = (head == remote and st.get('current_round') == 81 and len(closed) == len(IDS) and len(posts) >= 294
      and len(hit) == 0 and len(wc_bad) == 0 and '## 12.' in log and '## 13.' in log)
print('FINAL_CHECK=%s' % ('PASS' if ok else 'FAIL'))
sys.exit(0 if ok else 1)
