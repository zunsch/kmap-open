"""Keep hand-written summaries in step with the levels.

A data folder made by another exporter (no views.json) has texts and lists a person wrote. Everything in them that
depends on a level is recomputed here every time the levels are, so an old letter is never left beside a new one:
rank and XP, fields, directions, field pairs, combinations, milestones already reached. A sentence that names a level
is kept as a template in texts.json, {"zh": {"id.class.mainWhy": "... {level:Metaethics} ..."}}, and filled in here.

Placeholders: {level:SKILL} {field:FIELD} {top} (the highest fields) {topv} (their value) {dir1} {fit1} ... {xp} {lv} {rank}.
A path is names joined by dots; [x] picks a list item by number or by its id; "arch:" in front means arch.json.
"""
import datetime as dt, json, os, re
from . import levels as L

GV = L.GV
RANK = dict(zh=dict(F='未入门', E='新手', D='学徒', C='熟手', B='精英', A='大师', S='宗师'), en=dict(F='Not started', E='Novice', D='Apprentice', C='Journeyman', B='Advanced', A='Master', S='Grandmaster'))


def able(n):
    """The letter as an ability: a letter nobody measured counts as D at most."""
    return 'D' if (n.get('i') or {}).get('qs') == 'pending' and GV(n['g']) > 2 else n['g']


def _median(gs): return sorted(gs, key=GV)[(len(gs) - 1) // 2]


def _at(root, path):
    """(container, key) of a path, or None when it is not there."""
    keys = [k for k in re.split(r'\.|\[|\]', path) if k]
    x, hold = root, None
    for k in keys:
        if isinstance(x, list): k = int(k) if k.isdigit() else next((i for i, y in enumerate(x) if isinstance(y, dict) and y.get('id') == k), None)
        try: hold, x = (x, k), x[k]
        except (KeyError, IndexError, TypeError): return None
    return hold


def refresh(K, lang, texts=None, arch=None, last=None):
    """Recompute, in place, every part of a hand-written kd.json (and arch.json) that depends on the levels in its tree."""
    z = lang == 'zh'; X = L._leaves_in_order(K['tree']); lv, dom = {}, {}
    for n, d in X:
        a = able(n); dom.setdefault(d, []).append((n['n'], a))
        if n['n'] not in lv or GV(a) > GV(lv[n['n']][1]): lv[n['n']] = (n['g'], a)
        if last and last.get(n.get('id') or n['n'], '') > str(n.get('last') or ''): n['last'] = last[n.get('id') or n['n']]
    lit = [n for n, _ in X if n['g'] != 'F']; V = {}
    I = K.get('id') or {}
    if I.get('level') and lit:
        xp, med = sum(GV(n['g']) for n in lit), _median([able(n) for n in lit])
        I['level'].update(xp=xp, lv=xp // 10, rank=med, rankName=RANK[lang][med], lit=len(lit), tot=len(X), dist={g: sum(n['g'] == g for n, _ in X) for g in 'ABCDEF'})
        V.update(xp=xp, lv=xp // 10, rank=RANK[lang][med])
    F = {}
    if I.get('attrs'):
        at = []
        for a in I['attrs']:
            top = sorted(dom.get(a[0], []), key=lambda x: -GV(x[1]))[:5]
            if not top: at.append(a); continue
            g = top[0][1]; names = list(dict.fromkeys(x[0] for x in top if GV(x[1]) >= min(4, GV(g))))
            at.append([a[0], round(sum(GV(x[1]) for x in top) / 5, 1), ('、'.join(names) + f' 是 {g}') if z else ', '.join(names) + f': {g}'])
        I['attrs'] = sorted(at, key=lambda x: -x[1]); F = {a[0]: a[1] for a in I['attrs']}
        hi = [a[0] for a in I['attrs'] if a[1] == I['attrs'][0][1]]; V.update(top=('、' if z else ', ').join(hi), topv=I['attrs'][0][1])
    for d in K.get('dir') or []:
        if not d.get('keys'): continue
        d['keys'] = [[n, lv[n][0] if n in lv else g] for n, g in d['keys']]
        d['fb'] = round(sum(GV(g) for _, g in d['keys']) / len(d['keys']), 2)
        if d.get('fa') is not None: d['fit'] = round((d['fa'] + d['fb']) / 2 + 1e-9, 2)
    for i, d in enumerate(sorted((d for d in K.get('dir') or [] if d.get('fit') is not None), key=lambda d: -d['fit'])[:5], 1): V[f'dir{i}'], V[f'fit{i}'] = d['n'], d['fit']
    fit = {d['n']: d.get('fit') for d in K.get('dir') or []}
    if (I.get('paths') or {}).get('to'): I['paths']['to'] = [[n, fit.get(n, v)] for n, v in I['paths']['to']]
    for xs in (K.get('sc') or {}).values():
        for x in xs if isinstance(xs, list) else []:
            gs = [lv[m][0] for m in x.get('m') or [] if m in lv] if isinstance(x, dict) else []
            if gs: x['g'] = min(gs, key=GV)
    pairs = {tuple(sorted(p['doms'])): p['works'] for p in (K.get('idt') or {}).get('pairs') or [] if p.get('works')}
    for y in K.get('syn') or []:
        w = pairs.get(tuple(sorted(y['doms'])))
        if w:
            a, b = w[0][0][:10], w[-1][0][:10]; y.update(works=len(w), first=a, last=b)
            if len(a) == len(b) == 10: y['span'] = (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
        q = sorted((lv[m][1] for m in y.get('p') or [] if m in lv), key=GV)[:6]
        if q: y['q'] = _median(q); y['g'] = min(y['cap'], y['q'], key=GV)
    for line in (K.get('plan') or {}).get('lines') or []:
        for q in line.get('tiers') or []:
            q.setdefault('all', q.get('ms') or [])          # every milestone is kept; only those not reached are shown
            q['ms'] = [m for m in q['all'] if m[0] not in lv or GV(lv[m[0]][1]) < GV(m[1])] or q['all'][-1:]
    lost = []

    def fill(m):
        k, _, n = m.group(1).partition(':')
        v = {'level': lambda: lv[n][0], 'field': lambda: F[n]}.get(k, lambda: V[k])
        try: return str(v())
        except KeyError: lost.append(m.group(1)); return m.group(0)
    for path, text in ((texts or {}).get(lang) or {}).items():
        root, p = (arch, path[5:]) if path.startswith('arch:') else (K, path)
        h = _at(root, p) if root is not None else None
        if h is None: lost.append(path); continue
        h[0][h[1]] = re.sub(r'\{(\w+(?::[^{}]+)?)\}', fill, text)
    if lost: raise ValueError('texts.json: nothing to fill in for ' + ', '.join(sorted(set(lost))[:5]))
    C = I.get('class') or {}
    for x in I.get('idn') or []:
        if str(x[0]).startswith('Lv ') and I.get('level'): x[0], x[1] = f"Lv {I['level']['lv']} · {I['level']['rankName']}", I['level'].get('rule', x[1])
        elif C.get('main') and C['main'] in str(x[0]): x[1] = C.get('mainWhy', x[1])


def extras(folder, lang):
    """(texts, arch.json) of a hand-made folder."""
    rd = lambda *p: json.load(open(os.path.join(folder, *p), encoding='utf-8')) if os.path.exists(os.path.join(folder, *p)) else None
    return rd('texts.json'), rd(lang, 'arch.json')
