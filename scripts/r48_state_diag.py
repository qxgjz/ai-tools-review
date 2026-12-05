# -*- utf-8 -*-
import io, json, os, subprocess

os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
raw = subprocess.run(['git', 'cat-file', '-p', 'origin/main:iteration_center/state.json'], capture_output=True).stdout
st = json.loads(raw.decode('utf-8'))
print('top keys:', list(st.keys()))
IDS = ['P0-CONTENT-TEMPLATE-EXPANSION-20261205', 'CTR-PAGE-ABOUT-20261027', 'CTR-PAGE-METHODOLOGY-20261205',
       'CTR-PAGE-RANKING-20261205', 'CTR-PAGE-BEST-AI-CHATBOTS-20261205', 'CTR-PAGE-COPILOT-REVIEW-20261205',
       'CTR-PAGE-OPENAI-ASTRA-20261205']


def walk(o, path=''):
    if isinstance(o, dict):
        if o.get('id') in IDS:
            print('FOUND %-45s path=%s status=%s completed_at=%s' % (
                o.get('id'), path, o.get('status'), o.get('completed_at')))
        for k, v in o.items():
            walk(v, path + '/' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + '[%d]' % i)


walk(st)
for k in ('current_todo', 'completed_todo', 'archived_todos', 'next_iteration_focus'):
    v = st.get(k)
    print('%s: type=%s len=%s' % (k, type(v).__name__, len(v) if hasattr(v, '__len__') else '-'))

posts = json.loads(subprocess.run(['git', 'cat-file', '-p', 'origin/main:data/posts.json'], capture_output=True).stdout.decode('utf-8'))
bad = [(p['slug'], p.get('readingTime'), p.get('wordCount')) for p in posts
       if str(p.get('readingTime', '')).strip() != '%d min' % max(1, round(p.get('wordCount', 0) / 200))]
print('readingTime mismatch sample:')
for b in bad[:8]:
    print('  ', b)
