# -*- coding: utf-8 -*-
"""R47 state.json 更新（window5/打磨师）"""
import io, json, os
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
P = 'iteration_center/state.json'
st = json.load(io.open(P, encoding='utf-8'))

st['current_round'] = 80
st['last_run'] = '2026-12-05T12:21:00+08:00'
st['last_batch_date'] = '2026-12-05'
st['last_iteration_date'] = '2026-12-05'
st['last_action'] = 'R47 打磨师：全库 title/excerpt 数据层修复 + 3 篇低分文章 zens 100 + 3 页 metadata 优化 + 52 篇模板垃圾清理'

st['gsc_zero_click_20261205']['window5_fix_20261205'] = {
 'root_cause': 'posts.json 的 title/excerpt 断句与截断，SERP 展示破损标题与 "...结尾" 描述',
 'title_fixed': 107,
 'excerpt_fixed': 234,
 'title_broken_remaining': 0,
 'title_50_60_chars': 211,
 'excerpt_120_155_chars': 291,
 'verified_at': '2026-12-05T12:21:00+08:00',
}

st['ctr_optimization_20261205']['window5_completed_20261205'] = {
 'CTR-PAGE-RANKING-20261205': {'file': 'app/ranking/layout.tsx', 'title': 'Best AI Tools Ranking 2026: Top 10 Ranked & Scored', 'title_len': 50, 'desc_len': 132},
 'CTR-PAGE-BEST-AI-CHATBOTS-20261205': {'file': 'data/posts.json', 'slug': 'best-ai-chatbots-2026', 'title_len': 57, 'meta_len': 149},
 'CTR-PAGE-COPILOT-REVIEW-20261205': {'file': 'data/posts.json', 'slug': 'microsoft-365-copilot-review-2026', 'title_len': 54, 'meta_len': 144},
 'CTR-PAGE-HOMEPAGE-20261102': {'status': 'deferred', 'reason': 'root layout 默认 title 全站共用，单独改首页需 page 级 metadata，避免影响全站 fallback，登记后续处理'},
 'extra_pages': [
   {'file': 'app/about/page.tsx', 'title_len': 49, 'desc_len': 142},
   {'file': 'app/methodology/page.tsx', 'title_len': 50, 'desc_len': 134},
 ],
}

st['content_quality_20261205'] = {
 'scan_total': 291,
 'zens_low_under_70': 0,
 'fixed_three': [
   {'slug': 'how-to-use-ai-for-research-paper-2026', 'before': 63, 'after': 100, 'flesch': 21.0},
   {'slug': 'how-to-use-ai-for-small-business-2026', 'before': 63, 'after': 100, 'flesch': 30.7},
   {'slug': 'best-ai-detection-tools-2026', 'before': 63, 'after': 100, 'flesch': 22.5},
 ],
 'note': '3 篇补 TL;DR(BLUF)+FAQ 段后 zens 100；Flesch 实测 21-31，未达 50，主因技术专有名词音节密度与长句(平均 22-23 词/句)',
 'junk_cleanup': {'articles_touched': 52, 'cover_table_removed': 29, 'heading_syntax_fixed': 33, 'brand_leak_fixed': 24, 'tldr_2026_dedup': 56},
 'p0_open': {'articles_with_ai_template_expansion': 33, 'articles_over_60k_chars': 32,
             'desc': '33 篇正文含 "In today\'s rapidly evolving AI landscape" 套话扩写段（60k-100k 字符），需逐篇删除模板段并保留 FAQ/Conclusion/内链'},
 'verified_at': '2026-12-05T12:21:00+08:00',
}

st['total_issues_fixed'] = int(st.get('total_issues_fixed') or 0) + 8
st['total_pages_optimized'] = int(st.get('total_pages_optimized') or 0) + 3

todo = {
 'id': 'P0-CONTENT-TEMPLATE-EXPANSION-20261205',
 'priority': 'P0',
 'title': '清理 33 篇 AI 套话扩写段（60k+ 字符正文）',
 'description': 'data/posts.json 中 33 篇正文含 "In today\'s rapidly evolving AI landscape" 起的模板扩写（Detailed Feature Analysis / Performance Testing 等泛化段落），单篇 60k-109k 字符，稀释真实内容并拉低可读性。需逐篇删除模板段，保留 FAQ、Final Verdict、Conclusion、Related Reading 内链。',
 'how_to': 'python scripts/r47_trim_dry.py 识别候选；按 H2 白名单保留 FAQ/Final Verdict/Conclusion/In Simple Terms/Related Reading，其余模板段删除；删后 zens 复扫 >=70',
 'source': 'window5 r47 audit 2026-12-05',
 'status': 'pending',
 'assignee': '窗口5',
 'started_at': None,
 'progress': '已识别 33 篇；已做零风险清理（52 篇标题语法/填充表格/品牌泄漏）',
}
if not any(t.get('id') == todo['id'] for t in st.get('current_todo', [])):
    st.setdefault('current_todo', []).insert(0, todo)

st['last_iteration_summary'] = ('R47: 修复 posts.json BOM；title 107 条/excerpt 234 条改写，title 断句 0、excerpt 全部 120-155；'
 '3 篇低分文章 63->100；/ranking/ /about /methodology metadata 重写；52 篇模板垃圾清理（填充表格 29、标题语法 33、品牌泄漏 24）；'
 'tsc 0 错误；全库 291 篇 zens 低分 0。遗留：33 篇 AI 套话扩写待删、首页 metadata 待 page 级处理、Flesch 21-31 未达 50。')

io.open(P, 'w', encoding='utf-8', newline='\n').write(json.dumps(st, ensure_ascii=False, indent=2))
chk = json.load(io.open(P, encoding='utf-8'))
print('OK round', chk['current_round'], '| todos', len(chk['current_todo']), '| pending0', chk['current_todo'][0]['id'])
