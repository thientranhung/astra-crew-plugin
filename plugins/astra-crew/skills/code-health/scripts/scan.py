#!/usr/bin/env python3
"""code-health scan: build a READING LIST for the code-health skill.

The numbers here are leads that tell the reader where to look first.
They are not findings. Nothing is written outside --out, and the repo is never modified.

Usage:
  python3 scan.py --repo <repo-root> --out <dir> [--path <subdir>] [--since-days 90] [--since-commit <sha>]

--since-commit (incremental run): also lists the source files changed between <sha> and the HEAD
captured at start, with renames followed, so the skill reads only what moved since the last run.

Writes <out>/scan.json and <out>/reading-list.md.
Every metric names its source. A metric whose tool is missing is reported as "chưa đo" and never guessed.
"""
import argparse, collections, datetime, json, os, re, shutil, subprocess, sys

SRC_EXT = {'.go', '.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs', '.py', '.rb', '.java', '.kt',
           '.swift', '.rs', '.php', '.cs', '.dart', '.scala', '.vue', '.svelte'}
JS_EXT = {'.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs'}
SKIP_DIR = re.compile(r'(^|/)(vendor|node_modules|dist|build|out|coverage|\.next|\.nuxt|third_party|generated|__generated__|gen|migrations?)(/|$)')
SKIP_FILE = re.compile(r'(_test\.go|\.test\.[mc]?[jt]sx?|\.spec\.[mc]?[jt]sx?|_spec\.rb|test_.*\.py|_test\.py|\.pb\.go|_gen\.go|\.gen\.[jt]s|\.generated\..*|\.d\.ts|\.min\.js|zz_generated.*)$')
TEST_DIR = re.compile(r'(^|/)(tests?|__tests__|testdata|fixtures?|e2e|mocks?)(/|$)')


def run(cmd, cwd, inp=None, timeout=900, env=None):
    try:
        p = subprocess.run(cmd, cwd=cwd, input=inp, capture_output=True, text=True, timeout=timeout, env=env)
        return p.returncode, p.stdout, p.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, '', str(e)


def is_source(path):
    ext = os.path.splitext(path)[1]
    return ext in SRC_EXT and not SKIP_DIR.search(path) and not SKIP_FILE.search(path) and not TEST_DIR.search(path)


def git_files(repo, sub):
    rc, out, err = run(['git', 'ls-files', '-z', '--', sub or '.'], repo)
    if rc != 0:
        sys.exit('not a git repo or git failed: ' + err)
    return [p for p in out.split('\0') if p and is_source(p) and os.path.isfile(os.path.join(repo, p))]


def count_lines(repo, path):
    try:
        with open(os.path.join(repo, path), 'rb') as f:
            return sum(1 for _ in f)
    except OSError:
        return 0


def generated_header(repo, path):
    try:
        with open(os.path.join(repo, path), 'r', errors='ignore') as f:
            head = f.read(600)
        return bool(re.search(r'(Code generated .* DO NOT EDIT|@generated|auto-generated)', head, re.I))
    except OSError:
        return False


def churn(repo, since_days, files):
    fileset = set(files)
    rc, out, _ = run(['git', 'log', '--since=%d.days' % since_days, '--no-merges', '--name-only', '--format=@@%H'], repo)
    if rc != 0:
        return None, None, 0
    commits, pairs = collections.Counter(), collections.Counter()
    blocks = [b for b in out.split('@@') if b.strip()]
    for b in blocks:
        touched = sorted(set(x.strip() for x in b.splitlines()[1:] if x.strip() in fileset))
        for t in touched:
            commits[t] += 1
        if 2 <= len(touched) <= 25:  # wide sweeping commits say little about coupling
            for i in range(len(touched)):
                for j in range(i + 1, len(touched)):
                    pairs[(touched[i], touched[j])] += 1
    return commits, pairs, len(blocks)


def changed_since(repo, sha, head, fileset):
    """Source files changed between sha and head. Returns (rows, commit_count, note)."""
    if run(['git', 'cat-file', '-e', sha + '^{commit}'], repo)[0] != 0:
        return None, 0, 'không tìm thấy commit %s: chạy toàn bộ' % sha
    if run(['git', 'merge-base', '--is-ancestor', sha, head], repo)[0] != 0:
        return None, 0, 'commit %s không nằm trong lịch sử của HEAD (rebase/đổi nhánh?): chạy toàn bộ' % sha
    rc, out, _ = run(['git', 'rev-list', '--count', '--no-merges', '%s..%s' % (sha, head)], repo)
    ncommits = int(out.strip() or 0) if rc == 0 else 0
    rc, ns, _ = run(['git', 'diff', '--numstat', '-M', sha, head], repo)
    rc2, st, _ = run(['git', 'diff', '--name-status', '-M', sha, head], repo)
    numstat = {}
    for line in ns.splitlines():
        parts = line.split('\t')
        if len(parts) == 3:
            path = parts[2]
            if ' => ' in path:  # rename shown as a/{x => y}/b
                path = re.sub(r'\{[^{}]* => ([^{}]*)\}', r'\1', path).replace('//', '/')
            numstat[path] = (parts[0], parts[1])
    rows = []
    for line in st.splitlines():
        parts = line.split('\t')
        if len(parts) < 2:
            continue
        status, new = parts[0], parts[-1]
        old = parts[1] if status.startswith(('R', 'C')) else None
        if not (is_source(new) or (old and is_source(old))):
            continue
        if status != 'D' and new not in fileset:
            continue  # outside scope, generated, or test
        add, rem = numstat.get(new, ('?', '?'))
        rows.append({'status': status[0], 'file': new, 'old': old, 'added': add, 'removed': rem})
    return rows, ncommits, 'git diff -M %s..%s' % (sha[:10], head[:10])


FAKE_PATH = re.compile(r'(fake|inmem|in_memory|memstore|memrepo|stub)', re.I)
COPY_MARK = re.compile(r'(mirrors?\b|mirrored from|copied from|copy of\b|keep in sync|kept in sync|must match|same as .{0,40}\bin\b|duplicate[sd]? (of|from)|write-set|outside (this|the) ticket)', re.I)
# Strong markers say the copy was forced or is kept by hand; plain "mirrors" is only counted per file.
STRONG_MARK = re.compile(r'(write-set|outside (this|the) ticket|copied from|own copy|keep in sync|kept in sync|by hand|manually|byte-(identical|for-byte)|word-for-word)', re.I)
COMMENT = re.compile(r'^\s*(//|#|/?\*|--)')


def copy_markers(repo, files):
    hits = []
    for p in files:
        try:
            with open(os.path.join(repo, p), 'r', errors='ignore') as f:
                for i, line in enumerate(f, 1):
                    if COMMENT.match(line) and COPY_MARK.search(line):
                        hits.append({'file': p, 'line': i, 'text': line.strip()[:160], 'strong': bool(STRONG_MARK.search(line))})
        except OSError:
            pass
    return hits


def go_metrics(repo, go_files, scripts_dir):
    if not go_files:
        return None, 'không có file Go'
    if not shutil.which('go'):
        return None, 'chưa đo (không có lệnh go)'
    tool = os.path.join(scripts_dir, 'gofuncs')
    if not os.path.isfile(os.path.join(tool, 'main.go')):
        return None, 'chưa đo (thiếu scripts/gofuncs)'
    env = {**os.environ, 'GOWORK': 'off', 'GOTOOLCHAIN': 'local', 'GOFLAGS': ''}
    rc, out, err = run(['go', 'run', '.', os.path.abspath(repo)], tool, inp='\n'.join(go_files), env=env)
    if rc != 0:
        return None, 'chưa đo (go run lỗi: %s)' % err.strip()[:200]
    return json.loads(out or '[]'), 'go/ast (scripts/gofuncs; cyclomatic tính cả closure; số dòng hàm Go tính cả comment, eslint thì không)'


def find_eslint(repo, path):
    root = os.path.abspath(repo)
    d = os.path.dirname(os.path.join(root, path))
    while d.startswith(root):
        cand = os.path.join(d, 'node_modules', '.bin', 'eslint')
        if os.path.isfile(cand):
            return cand, d
        if d == root:
            break
        d = os.path.dirname(d)
    return None, None


ESL_RULES = [
    '{"complexity":["warn",0]}',
    '{"max-lines-per-function":["warn",{"max":0,"skipBlankLines":true,"skipComments":true}]}',
    '{"max-params":["warn",0]}',
]
NUM = re.compile(r'\((\d+)\)|complexity of (\d+)')
NAME = re.compile(r"^(?:Async )?(?:[Aa]rrow function|[Ff]unction|[Mm]ethod|[Gg]enerator function|[Aa]sync function|[Aa]sync method)?\s*'([^']+)'")


def js_metrics(repo, js_files):
    if not js_files:
        return None, 'không có file JS/TS'
    groups, missing = collections.defaultdict(list), 0
    for p in js_files:
        bin_, base = find_eslint(repo, p)
        if not bin_:
            missing += 1
            continue
        groups[(bin_, base)].append(os.path.relpath(os.path.join(repo, p), base))
    if not groups:
        return None, 'chưa đo (dự án không cài eslint; độ phức tạp hàm JS/TS chưa đo)'
    fns, notes = {}, []
    root = os.path.abspath(repo)
    for (bin_, base), files in groups.items():
        for i in range(0, len(files), 200):
            cmd = [bin_, '--format', 'json', '--no-warn-ignored']
            for r in ESL_RULES:
                cmd += ['--rule', r]
            rc, out, err = run(cmd + files[i:i + 200], base)
            try:
                data = json.loads(out)
            except ValueError:
                notes.append('eslint lỗi ở %s: %s' % (os.path.relpath(base, root), (err or out).strip()[:160]))
                break
            for fr in data:
                rel = os.path.relpath(fr['filePath'], root)
                for m in fr.get('messages', []):
                    rule, msg = m.get('ruleId'), m.get('message', '')
                    if rule not in ('complexity', 'max-lines-per-function', 'max-params'):
                        continue
                    key = (rel, m.get('line'), m.get('column'))
                    f = fns.setdefault(key, {'file': rel, 'line': m.get('line'), 'name': '', 'lines': None, 'params': None, 'cyclo': None})
                    nm = NAME.match(msg)
                    if nm and not f['name']:
                        f['name'] = nm.group(1)
                    num = NUM.search(msg)
                    n = int(num.group(1) or num.group(2)) if num else None
                    f[{'complexity': 'cyclo', 'max-lines-per-function': 'lines', 'max-params': 'params'}[rule]] = n
    src = 'eslint của dự án + --rule complexity / max-lines-per-function / max-params'
    if missing:
        src += '; %d file không có eslint nên chưa đo' % missing
    if notes:
        src += '; ' + '; '.join(notes[:3])
    return list(fns.values()), src


def duplication(repo, sub):
    if not shutil.which('jscpd'):
        return None, 'chưa đo (không có jscpd; cài: npm i -g jscpd)'
    tmp = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'code-health-jscpd-%d' % os.getpid())
    run(['jscpd', '--silent', '--reporters', 'json', '--output', tmp, '--min-lines', '15',
         '--ignore', '**/node_modules/**,**/vendor/**,**/*_test.go,**/*.test.*,**/*.spec.*', sub or '.'], repo)
    try:
        with open(os.path.join(tmp, 'jscpd-report.json')) as f:
            d = json.load(f)
        dups = [{'a': x['firstFile']['name'], 'a_line': x['firstFile']['start'], 'b': x['secondFile']['name'],
                 'b_line': x['secondFile']['start'], 'lines': x['lines']} for x in d.get('duplicates', [])]
        return sorted(dups, key=lambda x: -x['lines'])[:40], 'jscpd (tối thiểu 15 dòng)'
    except (OSError, ValueError, KeyError):
        return None, 'chưa đo (jscpd chạy lỗi)'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--out', required=True)
    ap.add_argument('--path', default='')
    ap.add_argument('--since-days', type=int, default=90)
    ap.add_argument('--since-commit', default='')
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(a.out, exist_ok=True)
    t0 = datetime.datetime.now()
    rc, out, _ = run(['git', 'rev-parse', 'HEAD'], repo)
    head = out.strip() if rc == 0 else ''

    files = [p for p in git_files(repo, a.path) if not generated_header(repo, p)]
    lines = {p: count_lines(repo, p) for p in files}
    commits, pairs, ncommits = churn(repo, a.since_days, files)
    churn_src = ('git log --since=%d.days --no-merges (%d commit)' % (a.since_days, ncommits)) if commits is not None else 'chưa đo (git log lỗi)'
    commits, pairs = commits or collections.Counter(), pairs or collections.Counter()

    go_fns, go_src = go_metrics(repo, [p for p in files if p.endswith('.go')], scripts_dir)
    js_fns, js_src = js_metrics(repo, [p for p in files if os.path.splitext(p)[1] in JS_EXT])
    dups, dup_src = duplication(repo, a.path)
    fns = (go_fns or []) + (js_fns or [])
    for f in fns:
        f['churn'] = commits.get(f['file'], 0)

    def top(key, n, minv):
        xs = [f for f in fns if (f.get(key) or 0) >= minv]
        return sorted(xs, key=lambda f: -(f.get(key) or 0))[:n]

    files_sorted = sorted(files, key=lambda p: -lines[p])
    cold_giants = [p for p in files_sorted if lines[p] >= 1500 and commits.get(p, 0) <= 10][:20]
    swallowed = sorted([f for f in (go_fns or []) if f.get('blank_calls', 0) + f.get('empty_err_checks', 0) >= 3],
                       key=lambda f: -(f['blank_calls'] + f['empty_err_checks']))[:20]
    lang = collections.Counter(os.path.splitext(p)[1] for p in files)
    fakes = [p for p in files if FAKE_PATH.search(p)]
    markers = copy_markers(repo, files)
    changed, changed_commits, changed_src = (None, 0, '')
    if a.since_commit:
        changed, changed_commits, changed_src = changed_since(repo, a.since_commit, head, set(files))
    scan = {
        'repo': repo, 'path': a.path or '.', 'generated_at': t0.isoformat(timespec='seconds'), 'head_commit': head,
        'since_commit': a.since_commit or None, 'changed_since': changed, 'changed_commits': changed_commits,
        'changed_source': changed_src,
        'fakes': [{'file': p, 'lines': lines[p], 'churn': commits.get(p, 0)} for p in fakes],
        'copy_markers': [m for m in markers if m['strong']][:150],
        'copy_marker_files': [{'file': p, 'count': c} for p, c in collections.Counter(m['file'] for m in markers).most_common(30)],
        'sources': {'lines': 'đếm dòng file nguồn (đã lọc test, generated, vendor)', 'churn': churn_src,
                    'go_functions': go_src, 'js_functions': js_src, 'duplication': dup_src},
        'files': len(files), 'languages': dict(lang.most_common()),
        'largest_files': [{'file': p, 'lines': lines[p], 'churn': commits.get(p, 0)} for p in files_sorted[:30]],
        'hot_files': [{'file': p, 'lines': lines.get(p, 0), 'churn': c} for p, c in commits.most_common(25)],
        'cold_giants': [{'file': p, 'lines': lines[p], 'churn': commits.get(p, 0)} for p in cold_giants],
        'co_change': [{'a': x, 'b': y, 'commits': c} for (x, y), c in pairs.most_common(15)],
        'top_complexity': top('cyclo', 30, 15), 'top_long_functions': top('lines', 30, 100),
        'top_params': top('params', 20, 7), 'possible_swallowed_errors': swallowed, 'duplication': dups,
        'counts': {'functions_measured': len(fns),
                   'cyclo_ge_30': sum(1 for f in fns if (f.get('cyclo') or 0) >= 30),
                   'lines_ge_150': sum(1 for f in fns if (f.get('lines') or 0) >= 150),
                   'params_ge_7': sum(1 for f in fns if (f.get('params') or 0) >= 7)},
    }
    scan['elapsed_s'] = round((datetime.datetime.now() - t0).total_seconds(), 1)
    with open(os.path.join(a.out, 'scan.json'), 'w') as f:
        json.dump(scan, f, indent=1, ensure_ascii=False)

    dash = lambda v: '-' if v is None else v
    def fn_rows(xs):
        return ['| Location | Name | Lines | Cyclo | Params | Churn |', '|---|---|---|---|---|---|'] + \
            ['| %s:%s | %s | %s | %s | %s | %s |' % (f['file'], f['line'], f.get('name') or '?', dash(f.get('lines')),
                                                    dash(f.get('cyclo')), dash(f.get('params')), f['churn']) for f in xs]
    file_rows = lambda xs: ['| File | Lines | Churn |', '|---|---|---|'] + ['| %s | %d | %d |' % (x['file'], x['lines'], x['churn']) for x in xs]
    L = ['# Reading list (code-health scan)', '',
         'These numbers are leads for where to read first. They are not findings and do not go into the report as a table.', '',
         'Repo %s, scope %s, %d source files, scan took %.1f s.' % (repo, a.path or '.', len(files), scan['elapsed_s']), '',
         'HEAD at scan start: %s' % (head or '?'), '',
         '## Sources', ''] + ['- %s: %s' % kv for kv in scan['sources'].items()]
    if a.since_commit:
        L += ['', '## Changed since last run (%s)' % changed_src, '']
        if changed is None:
            L += ['- ' + changed_src]
        else:
            L += ['%d commit (không tính merge), %d file nguồn đổi.' % (changed_commits, len(changed)), '']
            L += ['- %s %s%s (+%s/-%s, churn %d)' % (c['status'], c['file'], (' (từ %s)' % c['old']) if c['old'] else '',
                                                    c['added'], c['removed'], commits.get(c['file'], 0))
                  for c in sorted(changed, key=lambda c: c['file'])]
    L += ['', '## Most complex functions', ''] + fn_rows(scan['top_complexity'])
    L += ['', '## Longest functions', ''] + fn_rows(scan['top_long_functions'])
    L += ['', '## Most parameters', ''] + fn_rows(scan['top_params'])
    L += ['', '## Largest files', ''] + file_rows(scan['largest_files'])
    L += ['', '## Hot files (most commits)', ''] + file_rows(scan['hot_files'])
    L += ['', '## Cold giants (>= 1500 lines, <= 10 commits)', ''] + ['- %s (%d lines, churn %d)' % (x['file'], x['lines'], x['churn']) for x in scan['cold_giants']]
    L += ['', '## Files that change together', ''] + ['- %s <-> %s: %d commits' % (x['a'], x['b'], x['commits']) for x in scan['co_change']]
    L += ['', '## Possible swallowed errors (Go: blank-assigned calls or empty err checks)', ''] + \
         ['- %s:%s %s (blank=%d, empty-err=%d)' % (f['file'], f['line'], f['name'], f['blank_calls'], f['empty_err_checks']) for f in swallowed]
    L += ['', '## Hand-written fakes (compare every method with the real implementation)', ''] + \
         (['- %s (%d lines, churn %d)' % (x['file'], x['lines'], x['churn']) for x in scan['fakes']] or ['- không thấy file fake nào theo tên'])
    strong = [m for m in markers if m['strong']]
    L += ['', '## Comments that admit a forced or hand-kept copy (find the source and who folds it back)', '',
          '%d comment nhắc tới bản sao; %d nói rõ bản sao bị ép (write-set, ngoài ticket) hoặc giữ đồng bộ bằng tay.' % (len(markers), len(strong)), ''] + \
         (['- %s:%d %s' % (m['file'], m['line'], m['text']) for m in strong[:60]] or ['- không thấy'])
    if len(strong) > 60:
        L += ['- ... và %d chỗ nữa trong scan.json' % (len(strong) - 60)]
    L += ['', 'File có nhiều comment "mirrors / copy" nhất:', ''] + ['- %s: %d' % (x['file'], x['count']) for x in scan['copy_marker_files'][:15]]
    L += ['', '## Duplication', ''] + (['- %s:%s <-> %s:%s (%d lines)' % (d['a'], d['a_line'], d['b'], d['b_line'], d['lines']) for d in dups] if dups else ['- ' + dup_src])
    with open(os.path.join(a.out, 'reading-list.md'), 'w') as f:
        f.write('\n'.join(L) + '\n')
    print(json.dumps({'out': a.out, 'head_commit': head, 'changed_files': None if changed is None else len(changed),
                      'changed_commits': changed_commits, 'fakes': len(fakes), 'copy_markers': len(markers), 'copy_markers_strong': sum(1 for m in markers if m['strong']), 'files': len(files), 'functions_measured': len(fns), 'elapsed_s': scan['elapsed_s'],
                      'counts': scan['counts'], 'sources': scan['sources']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
