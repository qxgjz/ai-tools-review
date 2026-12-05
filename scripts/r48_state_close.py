# -*- utf-8 -*-
"""R48 state 收尾：关闭 7 条待办 + 记 POLISH-R48 + round+1；无 BOM 写回"""
import io, json, os, shutil, datetime
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
P = 'iteration_center/state.json'
st = json.load(io.open(P, encoding='utf-8-sig'))

CLOSE = {
    'P0-CONTENT-TEMPLATE-EXPANSION-20261205': '35篇(33 md + 2 html)AI套话模板段已删；同标题块5-gram Jaccard中位0.665-0.907→残留0；全库294篇zens复扫LOW<70=0；bytes 8.64MB→6.6MB',
    'CTR-PAGE-ABOUT-20261027': 'title 50字符 "About AIToolCrux: How We Test 291 AI Tools in 2026"；desc 142字符（120-155区间）',
    'CTR-PAGE-METHODOLOGY-20261205': 'title 54字符 "How We Score AI Tools (2026): Our 6 Criteria Explained"；desc 142字符',
    'CTR-PAGE-RANKING-20261205': 'title 50字符 "Best AI Tools Ranking 2026: Top 10 Ranked & Scored"；desc 132字符',
    'CTR-PAGE-BEST-AI-CHATBOTS-20261205': 'title 57字符 "Best AI Chatbots 2026: ChatGPT vs Claude vs Gemini Tested"；desc 149字符',
    'CTR-PAGE-COPILOT-REVIEW-20261205': 'title 54字符 "Microsoft 365 Copilot Review 2026: Worth It for Teams?"；desc 144字符',
    'CTR-PAGE-OPENAI-ASTRA-20261205': 'title 57字符 "OpenAI Astra Review 2026: Is $200/mo Worth It for Coding?"；desc 123字符；imp=2样本噪声，含价格/对比/疑问钩子，判定无需再改',
}
found = {}
for bucket in ('current_todo', 'next_iteration_focus'):
    for t in st.get(bucket) or []:
        if isinstance(t, dict) and t.get('id') in CLOSE:
            found[t['id']] = (bucket, t)
missing = [k for k in CLOSE if k not in found]
assert not missing, 'missing ids: %s' % missing
print('matched %d todos' % len(found))
for k, (b, t) in found.items():
    print('  %-46s bucket=%s status=%s keys=%s' % (k, b, t.get('status'), sorted(t.keys())[:8]))

now = '2026-12-05T23:40:00+08:00'
closed_records = []
for k, note in CLOSE.items():
    bucket, t = found[k]
    assert t.get('status') == 'pending', '%s status=%s' % (k, t.get('status'))
    t['status'] = 'completed'
    t['completed_at'] = now
    t['completed_by'] = 'window5/打磨师'
    t['result'] = note
    t['verified'] = True
    closed_records.append({
        'id': k, 'completed_at': now, 'completed_by': 'window5/打磨师',
        'summary': note,
    })

st.setdefault('completed_todo', []).append({
    'id': 'POLISH-R48-20261205',
    'title': 'R48 打磨师：模板内容清理 + CTR 闭环 + 83 个分类页 metadata 修复',
    'status': 'completed',
    'completed_at': now,
    'completed_by': 'window5/打磨师',
    'details': {
        'content_template_cleanup': '35 篇删除模板扩写段（33 md + 2 html），posts.json 8.64MB→6,606,511 bytes，无 BOM，strict UTF-8',
        'wordcount': '254 篇重算 wordCount/readingTime，不匹配 0',
        'zens_rescan': '294 篇 LOW<70 = 0',
        'flesch': '剔除表格后中位 47.1，<50 占 196/294（67%）——未达标，自动拆句方案因产生残句已否决',
        'ctr_pages': '6 页 title/desc 全部落在 50-60 / 120-155（about/methodology/ranking/chatbots/copilot/astra）',
        'category_template': 'app/category 与 app/subcategory generateMetadata 重写：去品牌后缀、去重复 AI/Tools、desc 不再硬切 160；模拟 14 主分类 + 69 子分类 = 83 页全部达标',
        'tsc': 'npx tsc --noEmit exit=0，无输出',
    },
})

st['current_round'] = int(st.get('current_round') or 0) + 1
st['last_run'] = now
st['last_updated'] = now
st['last_action'] = 'R48 polish: content template cleanup + CTR meta + category/subcategory metadata rewrite'

s = st.setdefault('r48_summary', {})
if isinstance(s, dict):
    s['polisher'] = {
        'run_at': now,
        'round': st['current_round'],
        'closed_todos': [r['id'] for r in closed_records],
        'category_pages_meta_fixed': 83,
        'flesch_median': 47.1,
        'flesch_below_50': 196,
    }

shutil.copy2(P, 'iteration_center/state.json.bak_polisher_20261205')
raw = json.dumps(st, ensure_ascii=False, indent=2)
io.open(P, 'w', encoding='utf-8', newline='\n').write(raw + '\n')

# 回读校验
chk = json.load(io.open(P, encoding='utf-8'))
b = io.open(P, 'rb').read(3)
print('\nrewritten: round=%s bytes=%d bom=%s' % (chk['current_round'], len(io.open(P,'rb').read()), b == b'\xef\xbb\xbf'))
print('completed_todo last = %s' % chk['completed_todo'][-1]['id'])
still = sum(1 for x in chk.get('next_iteration_focus') or [] if isinstance(x, dict) and x.get('status') == 'pending'
            and 'window5' in str(x.get('assigned_to') or '') + str(x.get('assignee') or ''))
print('next_iteration_focus window5 pending remaining = %d' % still)
