# -*- coding: utf-8 -*-
"""R48 长句拆分：仅在 ; / — / , and / , but / , so 处断句，输出前后 Flesch 对比。用法 [--apply]"""
import io, json, re, os, sys
os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')

SYL = re.compile(r'[aeiouy]+')


def syl(w):
    w = w.lower(); n = len(SYL.findall(w))
    if w.endswith('e') and n > 1: n -= 1
    return max(1, n)


def prose(txt):
    t = re.sub(r'```[\s\S]*?```', ' ', txt)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = re.sub(r'!?\[[^\]]*\]\([^)]*\)', ' ', t)
    t = re.sub(r'https?://\S+', ' ', t)
    lines = []
    for ln in t.split('\n'):
        s = ln.strip()
        if not s or s.startswith('|') or s.startswith('#'):
            continue
        if re.match(r'^[-*+]\s', s) or re.match(r'^\d+\.\s', s):
            continue
        if re.match(r'^[:\-\s|]+$', s):
            continue
        lines.append(s)
    return ' '.join(lines)


def flesch(txt):
    t = prose(txt)
    sents = [s for s in re.split(r'[.!?]+(?=\s|$)', t) if len(re.findall(r"[A-Za-z]", s)) > 3]
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", t)
    if not sents or not words:
        return 0.0, 0.0, 0
    asl = len(words) / len(sents)
    fr = 206.835 - 1.015 * asl - 84.6 * sum(syl(w) for w in words) / len(words)
    longs = sum(1 for s in sents if len(re.findall(r"[A-Za-z][A-Za-z'-]*", s)) > 30)
    return fr, asl, longs

P = 'data/posts.json'
APPLY = '--apply' in sys.argv
TARGETS = ['ai-coding-tools-comparison-2026', 'microsoft-365-copilot-review-2026', 'tabnine-review-2026',
           'replit-review-2026', 'stable-diffusion-review-2026']
MAXW = 27
CUTS = [('; ', '. '), (' — ', '. '), (', and ', '. '), (', but ', '. '),
        (', so ', '. '), (', while ', '. While ')]


def is_prose(s):
    st = s.strip()
    if not st or st.startswith('|') or st.startswith('#') or st.startswith('>'):
        return False
    if st.startswith('<') or '<!--' in st or '-->' in st:     # HTML 块/注释整体跳过
        return False
    if re.match(r'^[-*+]\s', st) or re.match(r'^\d+\.\s', st):
        return False
    if st.count('|') >= 2:
        return False
    return True


SAFE_SKIP = ('e.g.', 'i.e.', 'etc.', 'U.S.', 'vs.', '](', '**')


def wc(s):
    return len(re.findall(r"[A-Za-z][A-Za-z'-]*", s))


def cap(s):
    s = s.lstrip()
    return s[0].upper() + s[1:] if s else s


def split_sentence(sent):
    """返回拆分后的句子列表"""
    out = [sent]
    for _ in range(3):
        changed = False
        res = []
        for s in out:
            if wc(s) <= MAXW:
                res.append(s); continue
            best = None
            for sep, rep in CUTS:
                idx = s.find(sep, 40)
                while idx != -1:
                    left, right = s[:idx], s[idx + len(sep):]
                    if 6 <= wc(left) <= MAXW and 4 <= wc(right) <= MAXW:
                        bal = abs(wc(left) - wc(right))
                        if best is None or bal < best[0]:
                            best = (bal, idx, sep, rep, left, right)
                        break
                    idx = s.find(sep, idx + 1)
            if best:
                _, _, _, rep, left, right = best
                res.append(left.rstrip() + '.')
                res.append(cap(right))
                changed = True
            else:
                res.append(s)
        out = res
        if not changed:
            break
    return out


def process_body(txt):
    lines = txt.split('\n')
    new = []
    for ln in lines:
        if not is_prose(ln):
            new.append(ln); continue
        # 按句切（保留终止标点）
        parts = re.findall(r'[^.!?]+[.!?]*', ln)
        rebuilt = []
        for part in parts:
            stripped = part.strip()
            if not stripped:
                continue
            term = stripped[-1] if stripped[-1] in '.!?' else ''
            core = stripped[:-1] if term else stripped
            if wc(core) > MAXW and not any(k in core for k in SAFE_SKIP):
                pieces = split_sentence(core)
                if len(pieces) > 1:
                    rebuilt.append(' '.join(pieces) + (term or '.'))
                    continue
            rebuilt.append(stripped)
        new.append(' '.join(rebuilt) if rebuilt else ln)
    return '\n'.join(new)


d = json.load(io.open(P, encoding='utf-8'))
print('%-46s %6s %6s %6s %6s %5s' % ('slug', 'F_bef', 'F_aft', 'ASL_b', 'ASL_a', 'longs'))
sample = None
for p in d:
    if p['slug'] not in TARGETS:
        continue
    b = flesch(p['content'])
    newc = process_body(p['content'])
    a = flesch(newc)
    print('%-46s %6.1f %6.1f %6.1f %6.1f %5d->%d' % (p['slug'][:46], b[0], a[0], b[1], a[1], b[2], a[2]))
    if sample is None:
        # 取一处实际变更文本做人工核对
        for l1, l2 in zip(p['content'].split('\n'), newc.split('\n')):
            if l1 != l2:
                sample = (l1, l2); break
    if APPLY:
        p['content'] = newc

if sample:
    print('\n--- SAMPLE BEFORE ---\n', sample[0][:600])
    print('\n--- SAMPLE AFTER ---\n', sample[1][:600])

if APPLY:
    with io.open(P, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    raw = io.open(P, 'rb').read()
    json.loads(raw.decode('utf-8'))
    print('\nsaved bytes=%d bom=%s' % (len(raw), raw.startswith(b'\xef\xbb\xbf')))
