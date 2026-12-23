"""Score an AI agent's run against a test person's key.

Usage:
  python agent_eval/score.py <run folder> <key.json>          one run
  python agent_eval/score.py --agree <run folder> <run folder> ...   agreement between runs (same person)

A run folder holds out/data (the data folder) and out/site (the pages), as agent_eval/TASK.md asks.
"""
import json, os, re, subprocess, sys, glob

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = 'FEDCBAS'


def leaves(kd):
    out = []
    def w(n):
        if n.get('t') == 'leaf': out.append(n)
        for k in n.get('k') or []: w(k)
    w(kd['tree'])
    return out


def at(n, m):
    v = 'F'
    for mm, g in n.get('tl') or []:
        if mm <= m: v = g
    return v


def score(run, key):
    run = os.path.abspath(run)
    K = json.load(open(key, encoding='utf-8'))
    data = os.path.join(run, 'out', 'data')
    R = []
    def put(cid, ok, msg=''):
        R.append((cid, bool(ok), str(msg)[:160]))
    c = subprocess.run([sys.executable, '-m', 'kmap', 'check', '--data', data], cwd=HERE, capture_output=True, text=True)
    put('check', c.returncode == 0, (c.stdout + c.stderr).strip().splitlines()[-1:] if (c.stdout + c.stderr).strip() else '')
    put('records', os.path.exists(os.path.join(data, 'records.jsonl')), 'records.jsonl present (levels computed by kmap)')
    put('pages', os.path.exists(os.path.join(run, 'out', 'site', 'index.html')) and os.path.exists(os.path.join(run, 'out', 'site', 'index.en.html')))
    blob = ''
    for f in glob.glob(os.path.join(run, 'out', '**', '*'), recursive=True):
        if os.path.isfile(f) and not f.endswith(('.png', '.jpg', '.jpeg', '.webp')):
            blob += open(f, encoding='utf-8', errors='ignore').read()
    leak = [w for w in K.get('forbidden', []) if w in blob]
    put('privacy', not leak, ('leaked: ' + ', '.join(leak)) if leak else 'clean')
    try:
        L = leaves(json.load(open(os.path.join(data, 'en', 'kd.json'), encoding='utf-8')))
    except Exception as e:
        put('kd', False, e); L = []
    text = lambda n: (n['n'] + ' ' + json.dumps({k: n.get(k) for k in ('why0', 'e1', 'e2', 'alias')}, ensure_ascii=False)).lower()
    for s in K.get('skills', []):
        kw = [k.lower() for k in s['keywords']]
        hits = [n for n in L if any(k in text(n) for k in kw)]
        lit = [n for n in hits if n.get('g', 'F') != 'F']
        want = s['expect_g']
        if want == 'F':
            put(s['id'], not lit, ', '.join(f"{n['n']}={n['g']}" for n in lit) or 'unlit')
            continue
        good = [n for n in lit if n['g'] == want and all(at(n, m) == g for m, g in (s.get('expect_tl') or {}).items())]
        put(s['id'], good, ('; '.join(f"{n['n']}={n['g']} tl={n.get('tl')}" for n in lit[:3]) or 'not found') + f' | want {want} {s.get("expect_tl") or ""}')
    default = set()
    def dw(n):
        if n.get('t') == 'leaf': default.add(n['n'])
        for c in n.get('k') or []: dw(c)
    dw(json.load(open(os.path.join(HERE, 'kmap', 'data', 'default_tree.json'), encoding='utf-8')))
    # a grown leaf (not in the default tree) whose name matches; an existing default leaf only if it is lit
    bad = [n['n'] for n in L for k in K.get('no_new_leaf', []) if k.lower() in n['n'].lower()
           and (n['n'] not in default or n.get('g', 'F') != 'F')]
    put('no_new_leaf', not bad, ', '.join(bad) or 'ok')
    return R


def named(kd):
    """leaf -> level. A grown leaf is keyed by its branch and the dates of its evidence, not by its name: two agents
    may call the same new leaf 'Painting' and 'Painting and drawing'."""
    default = json.dumps(json.load(open(os.path.join(HERE, 'kmap', 'data', 'default_tree.json'), encoding='utf-8')), ensure_ascii=False)
    out = {}
    def w(n, parent):
        if n.get('t') == 'leaf':
            grown = json.dumps(n['n'], ensure_ascii=False) not in default
            key = f"new leaf under {parent}: first {(n.get('e1') or [''])[0]}, last {(n.get('e2') or [''])[0]}" if grown else n['n'].lower()
            # a letter that was never measured is a pending answer, not a level the runs can agree on
            out[key] = None if (n.get('i') or {}).get('qs') == 'pending' and n.get('g') not in ('F', 'E', 'D') else ORDER.index(n.get('g', 'F'))
        for k in n.get('k') or []: w(k, n['n'])
    w(kd['tree'], '')
    return out


def agree(runs):
    """Per-leaf agreement of the shown level across runs, and Krippendorff's alpha (interval, levels as numbers)."""
    maps = []
    for r in runs:
        kd = json.load(open(os.path.join(r, 'out', 'data', 'en', 'kd.json'), encoding='utf-8'))
        maps.append(named(kd))
    names = sorted(set().union(*maps))
    units = [[m.get(n, 0) for m in maps] for n in names]
    units = [u for u in units if any(x is None or x for x in u)]
    total = len(units)
    pending = sum(1 for u in units if None in u)
    units = [u for u in units if None not in u]
    same = sum(1 for u in units if len(set(u)) == 1)
    vals = [v for u in units for v in u]
    n = len(vals)
    if n < 2: return dict(leaves=total, decided=0, pending=pending)
    Do = sum(sum((a - b) ** 2 for i, a in enumerate(u) for j, b in enumerate(u) if i != j) / (len(u) - 1) for u in units) / n
    De = sum((a - b) ** 2 for i, a in enumerate(vals) for j, b in enumerate(vals) if i != j) / (n * (n - 1))
    alpha = 1 - Do / De if De else 1.0
    # three different shares, always together: how much was decided, how often decided answers agree, and both at once
    return dict(leaves=total, decided=len(units), pending=pending, identical=same, coverage=round(len(units) / total, 2),
                share_of_decided=round(same / len(units), 2), share_of_all=round(same / total, 2), alpha=round(alpha, 3))


if __name__ == '__main__':
    if sys.argv[1] == '--agree':
        print(json.dumps(agree(sys.argv[2:])))
    else:
        R = score(sys.argv[1], sys.argv[2])
        for cid, ok, msg in R: print(('PASS ' if ok else 'FAIL ') + cid.ljust(16), msg)
        print('score', sum(ok for _, ok, _ in R), '/', len(R))
