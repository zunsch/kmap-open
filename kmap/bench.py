"""Where does an essay stand in the outside world? Compare it, blind, with essays people already graded.

A rubric read by an AI gives a number with no outside anchor, and a teacher's 90 means "90 in that class". This
module puts the work between real papers whose standing is known (docs/AUTHORITY.md, "Outside samples"):

    kmap bench fetch --anchors samples                         download the graded samples (two public corpora)
    kmap bench make  --anchors samples --works essays --out b  mix them with your essays, codes instead of names
    ...  each judge (a fresh AI chat or a person) follows b/judge1/TASK.md and writes b/judge1/out.json ...
    kmap bench score --out b [--data mydata --skills map.json]  test the judges first; only then place your essays

One scale: 1 to 6 are the scores trained raters gave grade-10 essays (ASAP 2.0); 7 is an A paper by a final-year
undergraduate and 8 an A paper by a graduate student (MICUSP). The samples are not part of kmap; never republish them.
"""
import csv, glob, html, json, os, random, re, statistics, subprocess

SOURCES = {'asap': 'https://github.com/scrosseye/ASAP_2.0', 'micusp': 'https://github.com/mbod/MICUSP'}
UG, GR = 7, 8
PASS = dict(qwk=0.70, near=0.90, bias=0.50)      # fixed before any essay is placed


def fetch(folder):
    import zipfile
    os.makedirs(folder, exist_ok=True)
    for k, u in SOURCES.items():
        if not os.path.isdir(os.path.join(folder, k)): subprocess.run(['git', 'clone', '-q', '--depth', '1', u, os.path.join(folder, k)], check=True)
    z = os.path.join(folder, 'asap', 'ASAP_2_Final_github_train.zip')
    with zipfile.ZipFile(z) as f: f.extract('ASAP_2_Final_github_train.csv', os.path.join(folder, 'asap'))


def _tei(p):
    s = re.sub(r'<teiHeader.*?</teiHeader>', '', open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
    s = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(p|head|div|quote|list|item|note)[^>]*>', '\n\n', s)))
    return re.sub(r'\n\s*\n+', '\n\n', re.sub(r'[ \t]+', ' ', s)).strip()


def samples(folder, rnd, per=3, ug=8, gr=3, dept='PHI'):
    """[(score, id, text)]: `per` school essays for every score 1 to 6, then university papers of one department."""
    csv.field_size_limit(10 ** 9)
    by = {}
    with open(os.path.join(folder, 'asap', 'ASAP_2_Final_github_train.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            if r['grade_level'] == '10' and 60 <= len(r['full_text'].split()) <= 1300 and '@' not in r['full_text']: by.setdefault(int(r['score']), []).append(r)
    out = [(s, r['essay_id'], r['full_text']) for s in range(1, 7) for r in rnd.sample(by[s], per)]
    root = os.path.join(folder, 'micusp', 'corpus', 'MICUSP_XML', dept)
    for v, pat, n in ((UG, f'{dept}.G0*.xml', ug), (GR, f'{dept}.G[123]*.xml', gr)):
        fs = [(p, _tei(p)) for p in sorted(glob.glob(os.path.join(root, pat)))]
        fs = [x for x in fs if 850 <= len(x[1].split()) <= 3000]
        out += [(v, os.path.basename(p), t) for p, t in rnd.sample(fs, min(n, len(fs)))]
    return out


TASK = """You are an experienced, independent essay judge. `essays/` holds {n} essays by different writers on different topics, in part1.txt to part{p}.txt, each headed `=== CODE ===`. They differ in kind and length. Do not guess who wrote them.

Read every essay completely, then:
1. `order`: all {n} codes from the weakest to the strongest piece of argumentative writing (position and critical thinking, evidence and reasons, organisation, language). Compare essays with each other, two at a time; do not score them one by one. Do not reward length or difficult words in themselves. No ties.

Write out.json: {{"order": ["CODE", ...]}} with exactly the {n} codes. Read only this folder. No scripts that score text, no network.
"""


def make(anchors, works, out, judges=3, seed=1, **kw):
    """Write one reading folder per judge and KEY.json (never show it to a judge)."""
    rnd = random.Random(seed)
    fs = sorted(glob.glob(os.path.join(works, '*.txt')))
    if not fs: raise ValueError(f'no .txt essays in {works}')
    if os.path.isdir(out) and os.listdir(out): raise ValueError(f'{out} is not empty; use a new folder, so no judge reads an old essay')
    key, text = {}, {}

    def add(kind, score, i, t):
        c = ''.join(rnd.choice('BCDFGHJKLMNPQRSTVWXZ') for _ in range(4))
        if c in key: return add(kind, score, i, t)
        key[c], text[c] = dict(kind=kind, score=score, id=i), t.strip()
    for s, i, t in samples(anchors, rnd, **kw): add('sample', s, i, t)
    for p in fs: add('work', None, os.path.basename(p)[:-4], open(p, encoding='utf-8').read())
    for j in range(1, judges + 1):
        d = os.path.join(out, f'judge{j}', 'essays'); os.makedirs(d, exist_ok=True)
        cs = sorted(text); random.Random(seed * 100 + j).shuffle(cs)
        parts = ['']
        for c in cs:
            s = f'=== {c} ===\n{text[c]}\n\n'
            if parts[-1] and len(parts[-1]) + len(s) > 60000: parts.append('')
            parts[-1] += s
        for n, x in enumerate(parts, 1): open(os.path.join(d, f'part{n}.txt'), 'w', encoding='utf-8').write(x)
        open(os.path.join(out, f'judge{j}', 'TASK.md'), 'w', encoding='utf-8').write(TASK.format(n=len(cs), p=len(parts)))
    json.dump(key, open(os.path.join(out, 'KEY.json'), 'w'), indent=0)
    return len(text)


def place(order, code, scale):
    """The point on the scale that puts the fewest samples on the wrong side of `code` (the middle, if several do)."""
    pos = {c: i for i, c in enumerate(order)}
    vals = sorted(set(scale.values()))
    cuts = sorted({v for v in vals} | {(a + b) / 2 for a, b in zip(vals, vals[1:])} | {vals[0] - .5, vals[-1] + .5})
    err = {v: sum((s < v and pos[a] > pos[code]) or (s > v and pos[a] < pos[code]) for a, s in scale.items()) for v in cuts}
    m = min(err.values()); xs = [v for v in cuts if err[v] == m]
    return sum(xs) / len(xs)


def qwk(a, b):
    """Quadratic weighted kappa: 1 is the same marks, 0 is chance."""
    lo, hi = min(a + b), max(a + b); n = len(a)
    ra, rb = ([sum(x == v for x in xs) for v in range(lo, hi + 1)] for xs in (a, b))
    exp = sum((i - j) ** 2 * x * y / n for i, x in enumerate(ra) for j, y in enumerate(rb))
    return 1 - sum((x - y) ** 2 for x, y in zip(a, b)) / exp if exp else 1.0


def test(orders, scale):
    """Can the judges find the known score of a sample they were not told? Every sample is placed with the others."""
    truth, got = [], []
    for c, s in scale.items():
        rest = {k: v for k, v in scale.items() if k != c}
        truth.append(s); got.append(statistics.median(place(o, c, rest) for o in orders))
    lo, hi = min(truth), max(truth)
    near = [min(hi, max(lo, int(x + .5))) for x in got]
    r = dict(n=len(truth), qwk=round(qwk(truth, near), 2), near=round(sum(abs(x - y) <= 1 for x, y in zip(truth, near)) / len(truth), 2),
             bias=round(sum(g - t for g, t in zip(got, truth)) / len(truth), 2))
    r['passed'] = r['qwk'] >= PASS['qwk'] and r['near'] >= PASS['near'] and abs(r['bias']) < PASS['bias']
    return r


def score(out):
    """(test result, {work id: {scores: each judge's position, beat: samples it was put above}}). They are None when the judges failed the test."""
    key = json.load(open(os.path.join(out, 'KEY.json')))
    orders = []
    for p in sorted(glob.glob(os.path.join(out, 'judge*', 'out.json'))):
        o = json.load(open(p))['order']
        if sorted(o) != sorted(key): raise ValueError(f'{p}: must name every code exactly once')
        orders.append(o)
    if len(orders) < 2: raise ValueError('at least two judges are needed')
    scale = {c: k['score'] for c, k in key.items() if k['kind'] == 'sample'}
    t = test(orders, scale); t['judges'] = len(orders)
    where = {}
    for c, k in key.items():
        if k['kind'] != 'work': continue
        beat = {n: [[sum(o.index(a) < o.index(c) for a in g) for o in orders], len(g)] for n, g in
                (('school', [a for a, s in scale.items() if s < UG]), ('senior', [a for a, s in scale.items() if s == UG]), ('graduate', [a for a, s in scale.items() if s == GR]))}
        where[k['id']] = dict(scores=[place(o, c, scale) for o in orders], beat=beat) if t['passed'] else None
    return t, where


def store(data, t, places, info, day):
    """Write the placements into ratings.json and the test into bench.json. info: {work: {date, skills, own}}."""
    if not t['passed']: raise ValueError('the judges did not pass the test on the graded samples; nothing is written')
    p = os.path.join(data, 'ratings.json')
    R = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
    R = [r for r in R if not (r.get('rubric') == 'bench' and r['work'] in places)]
    for w, v in places.items():
        if w not in info: raise ValueError(f'{w}: no date and skills given')
        R.append(dict(work=w, date=info[w]['date'], skills=info[w]['skills'], own=info[w].get('own', 'own'), rubric='bench', scores=v['scores'], beat=v['beat']))
    json.dump(R, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(dict(t, date=day, samples=SOURCES), open(os.path.join(data, 'bench.json'), 'w'), indent=1)
