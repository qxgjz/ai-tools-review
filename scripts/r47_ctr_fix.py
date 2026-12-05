# -*- coding: utf-8 -*-
"""R47 CTR 修复 v2：安全策略
- title: 去外层引号 / 去 "| AIToolCrux" 后缀 / 22条人工补全 / 去尾部 "..."
- excerpt: 剥 Quick Answer 前缀 / >155 词边界截断且不留悬空片段 / 空值用 quickAnswer 或正文首段生成
"""
import io, json, os, re, sys

os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
APPLY = '--apply' in sys.argv
posts = json.load(io.open('data/posts.json', encoding='utf-8-sig'))

TITLE_FIX = {
 'best-paid-ai-tools-worth-buying-2026': 'Best Paid AI Tools 2026: 8 Worth Buying (No Waste)',
 'notion-ai-alternative-2026': '7 Best Notion AI Alternatives 2026 (Free & Paid)',
 'jasper-ai-alternative-2026': '7 Best Jasper AI Alternatives 2026 (Cheaper Picks)',
 'best-ai-scheduling-tools-2026': 'Best AI Scheduling Tools 2026: 8 Tested (Real Bookings)',
 'best-ai-podcast-tools-2026': 'Best AI Podcast Tools 2026: Top 5 for Recording & Editing',
 'best-ai-idea-generators-2026': 'Best AI Idea Generators 2026: 5 Tested for Startups',
 'midjourney-alternatives-2026': '6 Best MidJourney Alternatives 2026 (Free & Paid)',
 'best-ai-crm-tools-2026': 'Best AI CRM Tools 2026: Top 10 Compared for Sales',
 'best-ai-email-tools-2026': 'Best AI Email Tools 2026: Top 10 Reviewed & Ranked',
 'best-ai-translation-tools-2026': 'Best AI Translation Tools 2026: 10 Languages Tested',
 'best-ai-chatbots-2026': 'Best AI Chatbots 2026: ChatGPT vs Claude vs Gemini Tested',
 'best-ai-image-generators-2026': 'Best AI Image Generators 2026: Midjourney vs DALL-E vs FLUX',
 'best-ai-audio-tools-2026': 'Best AI Audio Tools 2026: TTS, Music & Editing Guide',
 'best-ai-video-generators-2026': 'Best AI Video Generators 2026: 10 Tested (Real Output)',
 'chatgpt-deep-review-2026': 'ChatGPT Review 2026: 30 Days, 500 Queries — Verdict',
 'claude-review-2026': 'Claude Review 2026: Best AI Assistant for Writing & Code',
 'jasper-review-2026': 'Jasper Review 2026: Best AI Writing Tool for Marketing',
 'best-free-ai-tools-2026': 'Best Free AI Tools 2026: Complete Guide to 40+ Picks',
 'jasper-vs-copy-ai-2026-comparison': 'Jasper vs Copy.ai 2026: 40 Campaigns — Real Results',
 'canva-ai-vs-adobe-firefly-2026-comparison': 'Canva AI vs Adobe Firefly 2026: We Tested Both 2 Weeks',
 'surfer-seo-vs-frase-2026-comparison': 'Surfer SEO vs Frase 2026: We Tested Both for 3 Weeks',
 'windsurf-vs-cursor-2026': 'Windsurf vs Cursor 2026: 2-Week Test, Which Wins?',
 'notion-ai-vs-obsidian-2026': 'Notion AI vs Obsidian 2026: Which Note-Taking App Wins?',
 'midjourney-vs-dalle-3-2026': 'MidJourney vs DALL-E 3 2026: Which AI Image Tool Wins?',
 'dify-vs-langchain-2026': 'Dify vs LangChain 2026: Which AI App Builder to Choose?',
 'dify-vs-coze-2026-comparison': 'Dify vs Coze 2026: Which AI Agent Builder Wins?',
 # 超长但语法完整的 29 条，压到 50-60 且保留钩子
 'chatgpt-vs-claude-2026-comparison': 'ChatGPT vs Claude 2026: Side-by-Side Comparison',
 'suno-alternatives': 'Best Suno Alternatives 2026: 9 Tested After Free Tier',
 'otter-ai-alternatives': '7 Best Otter.ai Alternatives 2026 (Price Hike Tested)',
 'quillbot-alternatives': '7 Best QuillBot Alternatives 2026 (Grammar & Tone)',
 'notion-ai-vs-salesforce-2026': 'Notion AI vs Salesforce Einstein 2026: Which Wins?',
 'aider-review': 'Aider AI Review 2026: Open-Source Coding Agent Tested',
 'n8n-review-2026': 'n8n Review 2026: Best Self-Hosted AI Workflow Tool?',
 'how-to-build-an-ai-agent': 'How to Build an AI Agent: Step-by-Step (No Code)',
 'what-is-an-ai-agent': 'What Is an AI Agent? 2026 Guide With Real Examples',
 'agenta-ai-review-2026': 'Agenta AI Review 2026: Best Open-Source Agent Builder?',
 'best-ai-text-to-speech-tools-2026': 'Best AI Text-to-Speech 2026: ElevenLabs vs Murf vs Cartesia',
 'best-ai-spreadsheet-tools-2026': 'Best AI Spreadsheet Tools 2026: Excel vs Sheets AI',
 'ai-tools-horrible-customer-support-2026': 'AI Tools With Worst Customer Support 2026 (User Reports)',
 'claude-code-vs-copilot-2026': 'Claude Code vs GitHub Copilot 2026: Which Agent Wins?',
 'suno-alternatives-2026': 'Best Suno Alternatives 2026: 7 Music AI Tools Compared',
 'kling-ai-alternatives-2026': 'Best Kling AI Alternatives 2026: Cheaper Video Generators',
 'chatgpt-vs-perplexity-2026': 'ChatGPT vs Perplexity 2026: Which Is Worth $20/Mo?',
 'elevenlabs-vs-murf-2026': 'ElevenLabs vs Murf 2026: Which Voiceover Tool to Pay For?',
 'best-ai-tools-for-youtube-creators-2026': 'Best AI Tools for YouTube Creators 2026: 12 Time-Savers',
 'runway-vs-sora-2026': 'Runway vs Sora 2026: Which AI Video Tool Fits You?',
 'best-ai-video-upscalers-2026': 'Best AI Video Upscalers 2026: 7 Tools for 4K Restore',
 'pika-vs-sora-2026': 'Pika vs Sora 2026: Credits vs Subscription, Which Fits?',
 'best-ai-tools-for-small-businesses-2026': 'Best AI Tools for Small Business 2026: 9 Picks That Pay',
 'best-ai-image-editing-tools-2026': 'Best AI Image Editing Tools 2026: 10 Tested for Design',
 'best-ai-text-to-image-generators-2026': 'Best AI Text-to-Image 2026: 8 Tested (DALL-E vs MJ)',
 'best-ai-art-generators-2026': 'Best AI Art Generators 2026: 8 Tested (MJ vs DALL-E)',
 'best-ai-audio-generators-2026': 'Best AI Audio Generators 2026: 9 Tested (ElevenLabs)',
 'best-ai-audio-editing-tools-2026': 'Best AI Audio Editing 2026: 8 Tested for Clean Mix',
 'best-ai-churn-prediction-tools-2026': 'Best AI Churn Prediction Tools 2026: 6 Tested (Pecan)',
}

TAIL = {'vs', 'vs.', 'and', 'or', 'for', 'the', 'a', 'an', 'with', 'to', 'of', 'in', 'on',
        'from', 'that', 'which', 'is', 'are', '&', '-', ':', '|'}

def strip_md(s):
    s = re.sub(r'<!--.*?-->', ' ', s or '', flags=re.S)
    s = re.sub(r'!\[[^\]]*\]\([^)]*\)', ' ', s)
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = re.sub(r'[#>*_`|]', ' ', s)
    s = s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&rsquo;', "'").replace('&mdash;', '—')
    return re.sub(r'\s+', ' ', s).strip()

def clean_lead(s):
    s = re.sub(r'^(Quick Answer:?|Meta Description:?)\s*', '', s, flags=re.I)
    s = re.sub(r'^\*+Last updated[^.]*\.\s*', '', s, flags=re.I)
    s = re.sub(r'^(Last updated[^.]*\.|Affiliate disclosure[^.]*\.|>\s*)\s*', '', s, flags=re.I)
    return s.strip()

def trim_meta(text, limit=152):
    """截到词边界，去掉悬空尾片段，保证括号闭合与句末标点"""
    out = text
    if len(text) > limit:
        cut = text[:limit]
        cut = cut[:cut.rfind(' ')] if ' ' in cut else cut
        words = cut.split()
        while words and words[-1].lower().strip('.,:;') in TAIL:
            words.pop()
        while words and re.match(r'(best(\s+\w+)?[.:]?|[0-9]+[.:]?)$', words[-1], re.I):
            words.pop()
        out = ' '.join(words).rstrip(' ,;:-—')
    # 尾部残词/悬空词再削一次（如截在 "over" 中间的 "o"）
    words = out.split()
    while words and len(re.sub(r'[^A-Za-z0-9]', '', words[-1])) <= 2 and \
            words[-1].lower().strip('.,:;') not in {'ai', 'us', 'uk', 'vr', 'ar', '3d', '2d', 'v6', 'v7', 's1'}:
        words.pop()
    while words and words[-1].lower().strip('.,:;') in TAIL:
        words.pop()
    out = ' '.join(words).rstrip(' ,;:-—.') if words else ''
    if out.count('(') > out.count(')'):
        out = re.sub(r'\([^()]*$', '', out).rstrip(' ,;:-—.')
    out = re.sub(r'\.{2,}$|…$', '', out).strip()
    if out and out[-1] not in '.!?':
        out += '.'
    return out

def first_body_line(content):
    c = re.sub(r'<!--.*?-->', '', content or '', flags=re.S)
    i = c.find('## TL;DR')
    seg = c[i:] if i >= 0 else c
    seg = re.sub(r'^## TL;DR.*?(?=\n## |\n# |\Z)', '', seg, flags=re.S)
    for line in seg.split('\n'):
        line = strip_md(line)
        if len(line) >= 70 and not line.lower().startswith(('key takeaways', 'tl;dr')):
            return line
    return ''

t_log, e_log, still = [], [], []
for p in posts:
    t0 = p['title'] or ''
    t = t0.strip().strip('"').strip()
    t = re.sub(r'\s*\|\s*AIToolCrux\s*$', '', t).strip()
    t = re.sub(r'\.{2,}$|…$', '', t).strip()
    if p['slug'] in TITLE_FIX:
        t = TITLE_FIX[p['slug']]
    if t != t0:
        t_log.append((p['slug'], t0, t))
    p['title'] = t
    if len(t) > 62 or (t.split() and t.split()[-1].lower().rstrip('.,:;') in TAIL):
        still.append((p['slug'], len(t), t))

    # ---- excerpt ----
    e0 = p.get('excerpt') or ''
    e = clean_lead(strip_md(e0))
    e = re.sub(r'\.{2,}$|…$', '', e).strip()
    target_ok = 118 <= len(e) <= 155
    if len(e) < 118:
        qa = clean_lead(strip_md((p.get('quickAnswer') or '')))
        body = first_body_line(p.get('content') or '')
        seed = qa if len(qa) >= 80 else body
        if seed:
            e = trim_meta((e + ' ' + seed).strip() if e else seed, 152)
        if len(e) < 118:
            cat = p.get('category') or 'AI tools'
            e = trim_meta('%s. Hands-on %s review with pricing, pros and cons, and a clear verdict.' % (p['title'], cat), 150)
    if len(e) > 155:
        e = trim_meta(e, 152)
    if not target_ok or e != e0:
        e_log.append((p['slug'], len(e0), len(e), e))
    p['excerpt'] = e

print('MODE', 'APPLY' if APPLY else 'DRY')
print('title 改动 %d | 仍疑似异常 %d' % (len(t_log), len(still)))
for s in still: print('  !', s)
print('excerpt 改动 %d' % len(e_log))
print('\n--- title 样本 ---')
for sl, a, b in t_log[:18]:
    print('  [%d->%d] %s\n    B: %s\n    A: %s' % (len(a), len(b), sl, a, b))
print('\n--- excerpt 样本 ---')
for sl, n0, n1, e in e_log[:14]:
    print('  [%d->%d] %s :: %s' % (n0, n1, sl, e))

if APPLY:
    io.open('data/posts.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(posts, ensure_ascii=False, indent=2))
    chk = json.load(io.open('data/posts.json', encoding='utf-8'))
    bt = [(p['slug'], len(p['title']), p['title']) for p in chk if len(p['title']) > 62]
    be = [(p['slug'], len(p['excerpt'])) for p in chk if not (110 <= len(p['excerpt']) <= 155)]
    print('\nVERIFY TOTAL %d | title>62: %d | excerpt 越界: %d' % (len(chk), len(bt), len(be)))
    for x in (bt + be)[:12]: print('  !', x)
