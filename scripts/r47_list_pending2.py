# -*- coding: utf-8 -*-
"""列 current_todo 中打磨师 pending"""
import io, json, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
st = json.load(io.open('iteration_center/state.json', encoding='utf-8'))
ct = st.get('current_todo', [])
print('current_todo', len(ct), 'completed_todo', len(st.get('completed_todo', [])))
if ct: print('SAMPLE KEYS', list(ct[0].keys()))
for t in ct:
    if t.get('status') != 'pending': continue
    a = ' '.join(str(t.get(k, '')) for k in ('assigned_to', 'assignee', 'owner', 'window'))
    if any(k in a for k in ('window5', '打磨师', 'polisher', 'Polisher')):
        print('%-44s %-4s %s' % (t.get('id'), t.get('priority'), (t.get('title') or t.get('task') or t.get('description') or '')[:70]))
print('\n--- 全部 pending（前 25）---')
for t in [x for x in ct if x.get('status') == 'pending'][:25]:
    print('%-44s %-4s %s' % (t.get('id'), t.get('priority'), (t.get('title') or t.get('task') or '')[:60]))
