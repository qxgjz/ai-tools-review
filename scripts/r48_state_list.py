# -*- utf-8 -*-
"""R48 只读：列出 window5/打磨师 pending 待办 + 顶层键"""
import io, json, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
p = 'iteration_center/state.json'
st = json.load(io.open(p, encoding='utf-8-sig'))
print('top keys:', list(st.keys()))
print('round=%s last_run=%s' % (st.get('current_round'), st.get('last_run')))
for bucket in ('current_todo', 'next_iteration_focus'):
    arr = st.get(bucket) or []
    hits = []
    for t in arr:
        if not isinstance(t, dict):
            continue
        who = t.get('assignee') or ''
        who2 = ' '.join(t.get('assigned_to') or []) if isinstance(t.get('assigned_to'), list) else ''
        if ('window5' in str(who) or '打磨师' in str(who) or 'window5' in who2 or '打磨师' in who2) and t.get('status') == 'pending':
            hits.append(t)
    print('\n[%s] total=%d window5_pending=%d' % (bucket, len(arr), len(hits)))
    for t in hits:
        print('  - %-46s %-3s %s' % (t.get('id'), t.get('priority'), (t.get('task') or t.get('description') or '')[:90]))
