"""Check a data folder before it becomes a page (docs/DATA.md).

Each rule here is one of the invariants the page relies on. A producer (kmap's own pipeline, an AI agent,
a hand export) can be wrong; this catches it before the page shows something inconsistent.
Usage: python -m kmap check --data <folder>
"""
import json, os, re

ORDER = 'FEDCBAS'
OK = lambda x: isinstance(x, str) and len(x) == 1 and x in ORDER


def _leaves(d):
    if isinstance(d, dict):
        if d.get('t') == 'leaf': yield d
        for v in d.values(): yield from _leaves(v)
    elif isinstance(d, list):
        for v in d: yield from _leaves(v)


def _branches(d, out):
    if isinstance(d, dict):
        if d.get('t') != 'leaf' and d.get('n'): out.add(d['n'])
        for v in d.get('k', []) or []: _branches(v, out)
    return out


def check_lang(folder, lang, txd_keys):
    P, W = [], []
    def ld(name):
        p = os.path.join(folder, lang, name)
        return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
    KD = ld('kd.json')
    if KD is None: return [f'{lang}: kd.json missing'], W
    for k in ('tree', 'tnow'):
        if k not in KD: P.append(f'{lang}: kd.{k} missing')
    if P: return P, W
    tnow = KD['tnow'][:7]
    M = KD.get('months') or []
    if M:
        if M != sorted(M): P.append(f'{lang}: months not in order')
        if M[-1] != tnow: P.append(f'{lang}: months end at {M[-1]}, tnow is {tnow}')
    for n in _leaves(KD['tree']):
        nm, g = n.get('n'), n.get('g')
        if not OK(g): P.append(f'{lang}: {nm}: level {g!r} is not one of {ORDER}'); continue
        i = n.get('i') or {}
        cap, q, f = i.get('cap'), i.get('q'), i.get('f')
        if f and f != g: P.append(f'{lang}: {nm}: panel says final {f}, page shows {g}')
        if i.get('qs') == 'pending':
            if OK(cap) and cap != g: P.append(f'{lang}: {nm}: quality pending, so it must show its cap {cap}, not {g}')
            if i.get('plus'): P.append(f'{lang}: {nm}: "+" needs a measured quality, but quality is pending')
        elif OK(cap) and OK(q) and g != 'F':
            if ORDER.index(min(cap, q, key=ORDER.index)) != ORDER.index(g):
                P.append(f'{lang}: {nm}: shown {g} is not min(cap {cap}, quality {q})')
        if i.get('plus') and not (OK(q) and ORDER.index(q) > ORDER.index(g)):
            P.append(f'{lang}: {nm}: "+" without a higher measured quality')
        tl = n.get('tl') or []
        if tl:
            if [m for m, _ in tl] != sorted(m for m, _ in tl): P.append(f'{lang}: {nm}: timeline not in order')
            if any(not OK(x) for _, x in tl): P.append(f'{lang}: {nm}: timeline has an unknown level')
            past = [x for m, x in tl if m[:7] <= tnow]
            if past and past[-1] != g: P.append(f'{lang}: {nm}: timeline at {tnow} is {past[-1]}, page shows {g}')
    lv = {}
    for n in _leaves(KD['tree']): lv.setdefault(n.get('n'), set()).add(n.get('g'))
    for x in KD.get('strong') or []:
        if isinstance(x, dict) and x.get('n') in lv and x.get('g') and x['g'] not in lv[x['n']]:
            P.append(f"{lang}: strongest list says {x['n']} is {x['g']}, the skill is {'/'.join(sorted(lv[x['n']]))}")
    br = _branches(KD['tree'], set())
    for r in KD.get('regions') or []:
        for b in r[1]:
            if b not in br: W.append(f'{lang}: region {r[0]}: branch {b!r} is not in the tree')
    idn = (KD.get('id') or {}).get('idn')
    if idn is not None and idn and len(idn) < 4:
        W.append(f'{lang}: id.idn has {len(idn)} nodes; the page expects the level node at position 4 and the work direction at 3')
    for k in ((KD.get('site') or {}).get('txt') or {}):
        if k not in txd_keys: W.append(f'{lang}: site.txt key {k!r} is not a text hook of this shell')
    G = ld('grades.json')
    if G:
        sc = G.get('scale') or []
        if sc and [s[1] for s in sc] != sorted((s[1] for s in sc), reverse=True): P.append(f'{lang}: grade scale must go from the highest cut to the lowest')
        lv = set((G.get('opt') or {}).get('levels') or [])
        if lv:
            miss = {r.get('lv') for r in G.get('school', []) if r.get('lv') and r.get('lv') not in lv}
            if miss: P.append(f'{lang}: school records use levels not in opt.levels: {sorted(miss)[:5]}')
        for r in G.get('school', []):
            if not re.match(r'\d{4}-\d{2}', str(r.get('d', ''))) or not isinstance(r.get('v'), (int, float)):
                P.append(f'{lang}: a school record needs a date d and a number v: {str(r)[:80]}'); break
    return P, W


def check(folder, here):
    langs = [l for l in ('zh', 'en') if os.path.isdir(os.path.join(folder, l))]
    P, W = [], []
    if not langs: return ['no language folder (zh/ or en/) found'], W
    for l in langs:
        keys = set(json.load(open(os.path.join(here, 'shell', f'txd.{l}.json'), encoding='utf-8')))
        p, w = check_lang(folder, l, keys); P += p; W += w
    if len(langs) == 2:
        la, lb = [sum(1 for _ in _leaves(json.load(open(os.path.join(folder, l, 'kd.json'), encoding='utf-8'))['tree'])) for l in ('zh', 'en')]
        if la != lb: P.append(f'zh has {la} skills, en has {lb}; the two languages must be the same data')
    for l in langs:
        lack = [f for f in ('card', 'evx', 'fore', 'arch', 'grades') if not os.path.exists(os.path.join(folder, l, f + '.json'))]
        kd = json.load(open(os.path.join(folder, l, 'kd.json'), encoding='utf-8')) if os.path.exists(os.path.join(folder, l, 'kd.json')) else {}
        if lack or not kd.get('id') or not kd.get('plan'): P.append(f'{l}: the views are not built yet; run: python -m kmap views --data {folder}')
    # (the page computes XP, tiers and attributes live from the leaves and reads only names from `strong`, so
    # stored summaries cannot contradict it; producers must still build text from final levels: see AGENT.md)
    if len(langs) == 2 and os.path.exists(os.path.join(folder, 'records.jsonl')):
        # languages are paired by id; pairing by position could silently light the wrong skill
        if not all(n.get('id') for l in langs for n in _leaves(json.load(open(os.path.join(folder, l, 'kd.json'), encoding='utf-8'))['tree'])):
            P.append('with two languages every leaf needs an `id`, the same in both (the untranslated name works)')
    if len(langs) == 2:
        ids = [[n.get('id') for n in _leaves(json.load(open(os.path.join(folder, l, 'kd.json'), encoding='utf-8'))['tree'])] for l in langs]
        if any(any(i) for i in ids):
            if not all(all(i) for i in ids): P.append('some leaves have an id and some do not; give every leaf an id (or none)')
            elif sorted(ids[0]) != sorted(ids[1]): P.append('zh and en leaves do not have the same ids')
            elif len(set(ids[0])) != len(ids[0]): P.append('two leaves share one id')
    # with labelled records present, every level must be what the records give (kmap/levels.py)
    if not P:
        from .levels import verify
        try:
            P += verify(folder)
            from . import guide, levels
            if os.path.exists(os.path.join(folder, 'records.jsonl')):
                names = {x for l in langs for n in _leaves(json.load(open(os.path.join(folder, l, 'kd.json'), encoding='utf-8'))['tree']) for x in [n['n'], n.get('id'), *(n.get('alias') or [])]}
                P += guide.problems(folder, names, set(levels.raw_skills(folder)))
            from . import works
            P += works.problems(folder, {n.get('id') or n['n'] for l in langs for n in _leaves(json.load(open(os.path.join(folder, l, 'kd.json'), encoding='utf-8'))['tree'])})
        except ValueError as e: P.append(str(e))
    elif os.path.exists(os.path.join(folder, 'records.jsonl')):
        W.append('records.jsonl present but not compared, fix the problems above first')
    if not os.path.exists(os.path.join(folder, 'records.jsonl')):
        W.append('no records.jsonl: levels cannot be checked against the evidence (docs/DATA.md)')
    return P, W
