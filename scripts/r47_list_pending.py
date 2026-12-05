# -*- coding: utf-8 -*-
"""列出打磨师 pending 待办"""
import io, json, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
st = json.load(io.open('iteration_center/state.json', encoding='utf-8'))
print('TOP KEYS', list(st.keys()))
todos = st.get('todos') or st.get('tasks') or []
print('TOTAL TODOS', len(todos))
for t in todos:
    a = str(t.get('assigned_to', '')) + ' ' + str(t.get('assignee', ''))
    if t.get('status') == 'pending' and ('window5' in a or '打磨师' in a or 'polisher' in a.lower()):
        print('%-46s | %-4s | %s' % (t.get('id'), t.get('priority'), (t.get('title') or t.get('description') or '')[:78]))
