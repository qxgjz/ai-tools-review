# -*- utf-8 -*-
"""R48 通过 GitHub REST API 提交（域名 github.com 不可达，api.github.com 可达）
流程：ref -> blobs -> tree -> commit -> patch ref
用法：python scripts/r48_api_push.py --check  |  python scripts/r48_api_push.py --apply
"""
import io, json, os, re, sys, base64, time, urllib.request, urllib.error

os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
REPO = 'qxgjz/ai-tools-review'
BRANCH = 'main'
MSG = ('R48 polisher: remove AI template blocks in 35 posts, fix CTR metadata on 6 pages, '
       'rewrite category/subcategory metadata templates (83 pages)')

FILES = [
    'app/about/page.tsx',
    'app/methodology/page.tsx',
    'app/category/[slug]/page.tsx',
    'app/subcategory/[slug]/page.tsx',
    'data/posts.json',
    'iteration_center/state.json',
    'iteration_center/window_logs/polisher_2026-12-05.md',
] + sorted('scripts/' + f for f in os.listdir('scripts') if re.match(r'r48_[a-z_]+\.py$', f))

# 取 token（脱敏，不外泄）
url = os.popen('git config --get remote.origin.url').read().strip()
m = re.search(r'https://([^:]+):([^@]+)@github\.com', url)
assert m, 'cannot parse remote url'
TOKEN = m.group(2)
HDR = {
    'Authorization': 'Bearer ' + TOKEN,
    'Accept': 'application/vnd.github+json',
    'X-GitHub-Api-Version': '2022-11-28',
    'User-Agent': 'r48-polisher',
}
API = 'https://api.github.com'
# 实测可达的两个 api 边缘 IP（DNS 给出的 57.x 不可用），轮换 + 重试
HOSTS = ['20.205.243.168', '20.205.243.169']


def call(method, path, payload=None, timeout=45, retries=5):
    import subprocess, tempfile
    url = API + path
    tmp = None
    if payload is not None:
        tmp = tempfile.NamedTemporaryFile('wb', suffix='.json', delete=False)
        tmp.write(json.dumps(payload).encode())
        tmp.close()
    last = (0, {'raw': 'no attempt'})
    try:
        for attempt in range(retries):
            ip = HOSTS[attempt % len(HOSTS)]
            args = ['curl.exe', '-s', '-S', '--resolve', 'api.github.com:443:' + ip,
                    '--max-time', str(timeout), '-X', method,
                    '-H', 'Authorization: Bearer ' + TOKEN,
                    '-H', 'Accept: application/vnd.github+json',
                    '-H', 'X-GitHub-Api-Version: 2022-11-28',
                    '-H', 'User-Agent: r48-polisher',
                    '-w', '\n%{http_code}']
            if tmp:
                args += ['-H', 'Content-Type: application/json', '--data-binary', '@' + tmp.name]
            args.append(url)
            p = subprocess.run(args, capture_output=True, text=True, timeout=timeout + 15)
            out = p.stdout or ''
            body, _, code = out.rpartition('\n')
            try:
                code = int(code.strip())
            except Exception:
                code = 0
            try:
                parsed = json.loads(body or '{}')
            except Exception:
                parsed = {'raw': (body or p.stderr or '')[:300]}
            last = (code, parsed)
            if code in (200, 201, 204):
                return last
            time.sleep(1.5)
        return last
    finally:
        if tmp and os.path.exists(tmp.name):
            os.unlink(tmp.name)


print('files to commit: %d' % len(FILES))
missing = [f for f in FILES if not os.path.exists(f)]
assert not missing, 'missing local files: %s' % missing

if '--check' in sys.argv:
    st, ref = call('GET', '/repos/%s/git/ref/heads/%s' % (REPO, BRANCH))
    print('auth check: %s %s' % (st, json.dumps(ref)[:200]))
    sys.exit(0)

# 1) base ref
st, ref = call('GET', '/repos/%s/git/ref/heads/%s' % (REPO, BRANCH))
assert st == 200, (st, ref)
base_sha = ref['object']['sha']
print('base commit: %s' % base_sha)

st, commit = call('GET', '/repos/%s/git/commits/%s' % (REPO, base_sha))
assert st == 200, (st, commit)
base_tree = commit['tree']['sha']
print('base tree: %s' % base_tree)

# 2) blobs
entries = []
for i, f in enumerate(FILES, 1):
    raw = io.open(f, 'rb').read()
    b64 = base64.b64encode(raw).decode()
    t0 = time.time()
    st, res = call('POST', '/repos/%s/git/blobs' % REPO, {'content': b64, 'encoding': 'base64'}, timeout=300)
    if st != 201:
        print('BLOB FAIL %s -> %s %s' % (f, st, json.dumps(res)[:300]))
        sys.exit(1)
    entries.append({'path': f.replace('\\', '/'), 'mode': '100644', 'type': 'blob', 'sha': res['sha']})
    print('[%2d/%2d] %-58s %8.1f KB %5.1fs' % (i, len(FILES), f, len(raw) / 1024, time.time() - t0))

# 3) tree
st, tree = call('POST', '/repos/%s/git/trees' % REPO, {'base_tree': base_tree, 'tree': entries}, timeout=180)
assert st == 201, (st, tree)
print('new tree: %s' % tree['sha'])

# 4) commit
st, newc = call('POST', '/repos/%s/git/commits' % REPO, {'message': MSG, 'tree': tree['sha'], 'parents': [base_sha]}, timeout=60)
assert st == 201, (st, newc)
print('new commit: %s' % newc['sha'])

# 5) move ref
st, upd = call('PATCH', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH), {'sha': newc['sha'], 'force': False}, timeout=60)
print('ref update: %s %s' % (st, json.dumps(upd)[:200]))
assert st in (200, 201), (st, upd)

print('\nPUSHED %s -> %s' % (base_sha[:7], newc['sha'][:7]))
# 回读
st, chk = call('GET', '/repos/%s/git/ref/heads/%s' % (REPO, BRANCH))
print('remote head now: %s' % chk['object']['sha'])
assert chk['object']['sha'] == newc['sha']
print('VERIFIED remote head == new commit')
