# -*- utf-8 -*-
"""通用：按文件清单通过 GitHub API 提交（--resolve 双 IP + 重试）
用法：python scripts/r48_api_commit.py "msg" file1 file2 ...
"""
import io, json, os, re, sys, base64, time, subprocess, tempfile

os.chdir(r'C:\Users\通明街\Doubao\chats\2026-08-28\new-chat\ai-tools-review')
REPO = 'qxgjz/ai-tools-review'
BRANCH = 'main'
MSG = sys.argv[1]
FILES = sys.argv[2:]
assert FILES, 'no files'

url = os.popen('git config --get remote.origin.url').read().strip()
TOKEN = re.search(r'https://([^:]+):([^@]+)@github\.com', url).group(2)
API = 'https://api.github.com'
HOSTS = ['20.205.243.168', '20.205.243.169']


def call(method, path, payload=None, timeout=60, retries=6):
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
            args.append(API + path)
            p = subprocess.run(args, capture_output=True, text=True, timeout=timeout + 15)
            body, _, code = (p.stdout or '').rpartition('\n')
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


st, ref = call('GET', '/repos/%s/git/ref/heads/%s' % (REPO, BRANCH))
assert st == 200, (st, ref)
base_sha = ref['object']['sha']
st, commit = call('GET', '/repos/%s/git/commits/%s' % (REPO, base_sha))
assert st == 200, (st, commit)
base_tree = commit['tree']['sha']

entries = []
for f in FILES:
    raw = io.open(f, 'rb').read()
    st, res = call('POST', '/repos/%s/git/blobs' % REPO, {'content': base64.b64encode(raw).decode(), 'encoding': 'base64'}, timeout=120)
    assert st == 201, (f, st, res)
    entries.append({'path': f.replace('\\', '/'), 'mode': '100644', 'type': 'blob', 'sha': res['sha']})
    print('blob %-50s %6.1f KB' % (f, len(raw) / 1024))

st, tree = call('POST', '/repos/%s/git/trees' % REPO, {'base_tree': base_tree, 'tree': entries})
assert st == 201, (st, tree)
st, newc = call('POST', '/repos/%s/git/commits' % REPO, {'message': MSG, 'tree': tree['sha'], 'parents': [base_sha]})
assert st == 201, (st, newc)
st, upd = call('PATCH', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH), {'sha': newc['sha'], 'force': False})
assert st in (200, 201), (st, upd)
st, ref2 = call('GET', '/repos/%s/git/ref/heads/%s' % (REPO, BRANCH))
head = ref2['object']['sha']
print('commit=%s remote_head=%s match=%s' % (newc['sha'], head, head == newc['sha']))
assert head == newc['sha']
