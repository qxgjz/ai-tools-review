# -*- coding: utf-8 -*-
import io, json, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
st = json.load(io.open('iteration_center/state.json', encoding='utf-8'))
print('=== current_todo 全部 ===')
for t in st.get('current_todo', []):
    print('%-30s %-3s %-9s %-12s %s' % (t.get('id'), t.get('priority'), t.get('status'), str(t.get('assignee'))[:12], (t.get('title') or '')[:60]))
print('\n=== archived_todos ===')
ar = st.get('archived_todos', [])
print('count', len(ar))
pend = [t for t in ar if t.get('status') == 'pending']
print('pending in archived', len(pend))
for t in pend[:20]:
    print('%-40s %-3s %-14s %s' % (t.get('id'), t.get('priority'), str(t.get('assignee'))[:14], (t.get('title') or '')[:56]))
print('\n=== ctr_optimization_20261205 ===')
print(json.dumps(st.get('ctr_optimization_20261205'), ensure_ascii=False, indent=1)[:1400])
