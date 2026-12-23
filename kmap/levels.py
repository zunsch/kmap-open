"""Compute every level from labelled records, so the result does not depend on which AI did the labelling.

Judgement stays with the producer (an AI agent or kmap's own pipeline): it reads the material and writes
`records.jsonl` (one labelled record per unit of evidence) and, if works were blind-rated, `ratings.json`.
This module does the arithmetic: the evidence cap per month, the blind quality, the final level, the
timeline, "+" and "quality pending", the panel fields and the counts on every branch. See docs/DATA.md.

Usage: python -m kmap levels --data <folder>     (rewrites kd.json in every language folder)
"""
import json, os, re, math, datetime as dt

ORDER = 'FEDCBAS'
GV = ORDER.index
DOING = {'do', 'create', 'argue', 'read'}
MINE = {'own', 'co', None}                                # quoted, unknown and AI-written material never shows the person doing it
FIELDS = {'type': DOING | {'ask', 'reflect'}, 'own': {'own', 'co', 'ai', 'quoted', 'unknown'}, 'register': {'careful', 'casual', 'venting', 'exercise'}}
VALUE_CUT = [(3.5, 'A'), (2.5, 'B'), (1.5, 'C'), (1.0, 'D')]
AP_CUT = [(4.5, 'B'), (3.5, 'C'), (2.5, 'D'), (1.5, 'E')]
BENCH_CUT = [(6.5, 'B'), (4, 'C'), (2, 'D')]          # position among graded essays (bench.py): 4 to 6 school, 7 and 8 university
CO_MAX = {'value': 2.49, 'ap': 4.49, 'bench': 6.0}                    # co-written work is scored but counts at most C
CUTS = {'value': VALUE_CUT, 'ap': AP_CUT, 'bench': BENCH_CUT}
HALF_LIFE = 6.0                                          # months: recent work weighs more


STD_MAX = {'official': 'S', 'school': 'B', 'indicator': 'C', 'estimate': 'C'}   # highest level each kind of basis can give


def _day(s):
    return dt.date.fromisoformat(str(s)[:10])


def _month(s):
    return str(s)[:7]


def _months(a, b):
    y, m = int(a[:4]), int(a[5:7])
    out = []
    while f'{y:04d}-{m:02d}' <= b:
        out.append(f'{y:04d}-{m:02d}')
        m += 1
        if m > 12: y, m = y + 1, 1
    return out


def _end(month):
    y, m = int(month[:4]), int(month[5:7])
    nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
    return nxt - dt.timedelta(days=1)


def corrections(folder):
    """corrections.jsonl: later fixes to the evidence, newest last. The original line is never edited."""
    p = os.path.join(folder, 'corrections.jsonl')
    if not os.path.exists(p): return []
    return sorted((json.loads(x) for x in open(p, encoding='utf-8') if x.strip()), key=lambda c: c['date'])


def _valid(recs, rates):
    seen = set()
    for r in recs:
        if not r.get('id'): raise ValueError('a record has no id: ' + str(r)[:80])
        if r['id'] in seen: raise ValueError(f'two records share the id {r["id"]}')
        seen.add(r['id'])
        _day(r['date'])
        if not isinstance(r.get('skills'), list): raise ValueError(f'{r["id"]}: skills must be a list')
        for k, ok in FIELDS.items():
            if r.get(k) not in ok: raise ValueError(f'{r["id"]}: {k} must be one of {", ".join(sorted(ok))}, not {r.get(k)!r}')
    for p in rates:
        if not p.get('work'): raise ValueError('every rating needs `work`, the id of the piece it rates: ' + str(p)[:80])
        if p.get('own', 'own') not in FIELDS['own']: raise ValueError(f'{p["work"]}: own must be one of {", ".join(sorted(FIELDS["own"]))}')
        rub = p.get('rubric', 'value')
        if p.get('source', 'ai') not in ('ai', 'outside'): raise ValueError(f'{p["work"]}: source must be ai or outside')
        if rub not in CUTS: raise ValueError(f'{p["work"]}: rubric must be value, ap or bench (other scales go in standards.json)')
        for x in [y for s in p.get('scores') or [] for y in (s if isinstance(s, list) else [s])]:
            if not isinstance(x, (int, float)) or not 0 <= x <= {'ap': 5, 'value': 4, 'bench': 9}[rub]: raise ValueError(f'{p["work"]}: score {x!r} is outside the {rub} scale')
    for r in recs:
        o = r.get('outside')
        if not o: continue
        if not isinstance(o, dict): raise ValueError(f'{r.get("id")}: outside must be null or an object')
        if o.get('kind') == 'official': raise ValueError(f'{r.get("id")}: an official result goes in standards.json, with its scale')
        if o.get('kind') not in set(EXPERT) | {'grade'}: raise ValueError(f'{r.get("id")}: unknown outside kind {o.get("kind")}')
        if o['kind'] == 'comment' and o.get('verdict') not in VERDICT:
            raise ValueError(f'{r.get("id")}: a comment needs a verdict: meets, mixed or below')
        if o.get('stage') and o['stage'] not in STAGE: raise ValueError(f'{r.get("id")}: stage must be one of {", ".join(STAGE)}')
        if o['kind'] == 'comment' and o.get('verdict') == 'meets' and not o.get('stage'):
            raise ValueError(f'{r.get("id")}: a favourable comment needs the stage it was judged at ({", ".join(STAGE)}): it shows that the work meets that stage, no more')
        if o['kind'] == 'grade' and o.get('stage') not in STAGE:
            raise ValueError(f'{r.get("id")}: a grade needs a stage: {", ".join(STAGE)}')


RATE_SET = ('own', 'date', 'skills', 'context', 'scores')
REC_SET = ('own', 'date', 'skills', 'type', 'register', 'outside', 'private', 'practice', 'excerpt', 'excerpt_zh', 'excerpt_en', 'title', 'title_zh', 'title_en')


def _fix(items, key, fixes):
    by = {}
    for c in fixes: by.setdefault(c['id'], []).append(c)
    out = []
    for r in items:
        cs = by.get(r.get(key), [])
        if next((c['withdraw'] for c in reversed(cs) if 'withdraw' in c), False): continue      # the latest word counts
        for c in cs: r = dict(r, **{k: v for k, v in (c.get('set') or {}).items() if key == 'id' or (k in RATE_SET and not (k == 'scores' and r.get('rubric') == 'bench'))})
        out.append(r)
    return out


def load(folder, known=None):
    """Records and ratings with the corrections applied. `known`: only what had been written down by that day
    (a record's `logged` date, when it has one), so an old judgement can be seen as it was made then."""
    recs, rates = [], []
    p = os.path.join(folder, 'records.jsonl')
    if os.path.exists(p): recs = [json.loads(ln) for ln in open(p, encoding='utf-8') if ln.strip()]
    p = os.path.join(folder, 'ratings.json')
    if os.path.exists(p):
        rates = json.load(open(p, encoding='utf-8'))
    _valid(recs, rates)
    if any(p.get('rubric') == 'bench' for p in rates):
        b = os.path.join(folder, 'bench.json')
        if not os.path.exists(b) or not json.load(open(b, encoding='utf-8')).get('passed'): raise ValueError('ratings.json has bench positions, but bench.json does not show that the judges passed the test on graded samples')
    if known:
        recs, rates = [r for r in recs if r['date'][:10] <= known], [p for p in rates if p['date'][:10] <= known]
        gone = {r.get('id') for r in recs if r.get('logged') and r['logged'][:10] > known}
        recs = [r for r in recs if r.get('id') not in gone]
        rates = [p for p in rates if p.get('work') not in gone and (p.get('logged') or '')[:10] <= known]
    fixes = [c for c in corrections(folder) if not known or c['date'][:10] <= known]
    ids = {r.get('id') for r in recs} | {p.get('work') for p in rates}
    lost = [c['id'] for c in fixes if c['id'] not in ids]
    if lost and not known: raise ValueError('corrections.jsonl: no such record or work: ' + ', '.join(map(str, lost[:5])))
    recs, rates = _fix(recs, 'id', fixes), _fix(rates, 'work', fixes)
    _valid(recs, rates)          # again: a correction can be wrong too
    pics = {r['id'] for r in recs if r.get('kind') == 'image'}
    bad = [p['work'] for p in rates if p['work'] in pics and p.get('source') != 'outside']
    if bad: raise ValueError('ratings.json: AI never scores visual work, whatever skill it is credited to: ' + ', '.join(map(str, bad[:5])))
    names = {r['id']: set(r['skills']) for r in recs}
    for p in rates:
        if p.get('rubric') == 'bench' and not set(p['skills']) <= names.get(p['work'], set()):
            raise ValueError(f'{p["work"]}: a placed essay needs its own record that names the same skills')
    return recs, rates


def load_standards(folder):
    """standards.json: results on an outside scale. Each: skill, standard, kind, date, level, optional result."""
    p = os.path.join(folder, 'standards.json')
    xs = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
    for x in xs:
        miss = [k for k in ('skill', 'standard', 'kind', 'date', 'level') if not x.get(k)]
        if miss: raise ValueError(f'standards.json: {x.get("skill")}: missing {", ".join(miss)}')
        if x['kind'] not in STD_MAX: raise ValueError(f'standards.json: {x["skill"]}: kind must be one of {", ".join(STD_MAX)}')
        if x['level'] not in ORDER: raise ValueError(f'standards.json: {x["skill"]}: level {x["level"]} is not one of {ORDER}')
        if GV(x['level']) > GV(STD_MAX[x['kind']]):
            raise ValueError(f'standards.json: {x["skill"]}: {x["kind"]} can give at most {STD_MAX[x["kind"]]}, not {x["level"]}')
    return xs


# Who may judge (docs/AUTHORITY.md). Lower number = more authority. A result on an official scale is tier 1 and
# lives in standards.json; blind AI ratings are tier 4, indicators and estimates tier 5.
EXPERT = {'admission': 2, 'publication': 2, 'exhibition': 2, 'comment': 3}
VERDICT = {'meets', 'mixed', 'below'}
STAGE = {'lower': 'D', 'upper': 'C', 'college': 'B', 'graduate': 'A'}      # the most a course of that stage can show


def stage_letter(st):
    return min(STAGE[st], 'B', key=GV)          # A is a body of work; no single judgement shows it


def _expert(r):
    """A qualified person's written judgement of this person's own work, or None."""
    o = r.get('outside')
    if not isinstance(o, dict) or o.get('kind') not in EXPERT or r.get('own', 'own') != 'own': return None
    # being selected, admitted or published is itself a favourable judgement; a comment must say what it is
    return o.get('verdict') or ('mixed' if o['kind'] == 'comment' else 'meets')


def expert_at(recs, day):
    """The judgement that decides on `day`: the highest tier, then the newest. None when nobody qualified judged."""
    xs = [r for r in recs if _expert(r) and _day(r['date']) <= day]
    if not xs: return None
    r = min(xs, key=lambda r: (EXPERT[r['outside']['kind']], -_day(r['date']).toordinal(), str(r.get('id'))))
    return dict(verdict=_expert(r), kind=r['outside']['kind'], by=r['outside'].get('by', ''), date=r['date'][:10], stage=r['outside'].get('stage') or 'upper')


def expert_floor(recs, day):
    """What favourable judgements show by `day`: the work met the stage it was judged at, and nothing about higher
    stages. Being admitted, shown or published counts for the stage of the selection (an undergraduate place asks for
    good upper-secondary work, so `upper` unless the record says otherwise)."""
    e = expert_at(recs, day)
    if e and e['verdict'] == 'below': return 'F', None
    ok = [r for r in recs if _expert(r) == 'meets' and _day(r['date']) <= day]
    if not ok: return 'F', None
    r = max(ok, key=lambda r: (GV(STAGE[r['outside'].get('stage') or 'upper']), r['date']))
    st = r['outside'].get('stage') or 'upper'
    return stage_letter(st), dict(by=r['outside'].get('by', ''), kind=r['outside']['kind'], date=r['date'][:10], stage=st)


def course_cap(recs, day):
    """What passed courses show: one course shows less than its stage, two different ones show the stage."""
    by = {}
    for r in recs:
        o = r.get('outside')
        if isinstance(o, dict) and o.get('kind') == 'grade' and r.get('own') in MINE and o.get('passed', True) and _day(r['date']) <= day:
            by.setdefault(o.get('stage', 'upper'), set()).add(json.dumps(o.get('by') or r.get('id'), ensure_ascii=False, sort_keys=True))
    best = 'F'
    for st, courses in by.items():
        g = STAGE[st] if len(courses) >= 2 else ORDER[max(1, GV(STAGE[st]) - 1)]
        best = max(best, g, key=GV)
    return min(best, 'B', key=GV)       # A is a body of work; courses alone never show it


def cap_at(recs, day):
    """How far the evidence dated on or before `day` can carry the level. A and S are never given here: they
    need a body of work, or an official result (standards.json)."""
    rs = [r for r in recs if _day(r['date']) <= day]
    if not rs: return 'F'
    x = expert_at(rs, day)
    did = [r for r in rs if r.get('type') in DOING and r.get('own') in MINE and r.get('register') != 'venting']
    times = {}          # one event counts once, however many records tell of it; a grade or a comment is not one more time of doing it
    for r in did:
        if isinstance(r.get('outside'), dict): continue
        k = r.get('practice') or r.get('work') or r.get('id') or id(r); times[k] = min(times.get(k, _day(r['date'])), _day(r['date']))
    own = sorted(times.values())
    if own and (own[-1] - own[0]).days >= 45: g = 'C'
    elif did or any(r.get('type') in DOING and r.get('own') == 'ai' for r in rs): g = 'D'
    else: g = 'E'
    g = max(g, course_cap(rs, day), expert_floor(rs, day)[0], key=GV)
    return min(g, 'C', key=GV) if x and x['verdict'] == 'below' else g


def admit(p):
    """(score, '') for one rated work, or (None, why not). The only place that decides which ratings are usable; the
    raters' scores are kept either way, and a work left out is never treated as a zero."""
    S = p.get('scores') or []
    if len(S) < (1 if p.get('source') == 'outside' else 2): return None, 'fewer than 2 raters'
    rub = p.get('rubric', 'value')
    if rub == 'bench':
        if max(S) - min(S) > 1: return None, 'judges put it more than 1 step apart'
        v = sorted(S)[(len(S) - 1) // 2]        # the middle judge; of two middle ones, the lower
    elif rub == 'ap':
        if max(S) - min(S) > 1: return None, 'raters differ by more than 1'
        v = sum(S) / len(S)
    else:
        rows = [s if isinstance(s, list) else [s] for s in S]
        means = [sum(r) / len(r) for r in rows]
        if len(rows[0]) == 1:       # one overall score each, in half points: only neighbouring scores agree
            if max(means) - min(means) > 0.5: return None, 'raters differ by more than half a point'
        elif max(means) - min(means) >= 0.5: return None, 'raters differ by 0.5 or more on average'
        if all(len(r) == len(rows[0]) for r in rows) and any(max(c) - min(c) >= 2 for c in zip(*rows)): return None, 'raters differ by 2 or more on one row'
        v = sum(means) / len(means)
    if p.get('own') == 'co': v = min(v, CO_MAX[rub])
    return v, ''




def lower_bound(ps, day):
    """Recency-weighted mean minus one standard error: what the recent works show with some certainty."""
    w = [0.5 ** (((day - _day(p['date'])).days / 30.44) / HALF_LIFE) for p, _ in ps]
    W = sum(w)
    m = sum(wi * v for wi, (_, v) in zip(w, ps)) / W
    var = sum(wi * (v - m) ** 2 for wi, (_, v) in zip(w, ps)) / W
    neff = W * W / sum(wi * wi for wi in w)
    return m - math.sqrt(var / neff)


def spread(ps, day):
    """(mean, standard error) with the same weights as `lower_bound`: says whether a change on the grade axis is more than noise."""
    w = [0.5 ** (((day - _day(p['date'])).days / 30.44) / HALF_LIFE) for p, _ in ps]; W = sum(w)
    m = sum(wi * v for wi, (_, v) in zip(w, ps)) / W
    return m, math.sqrt(sum(wi * (v - m) ** 2 for wi, (_, v) in zip(w, ps)) / W * sum(wi * wi for wi in w) / (W * W))


def visual_at(recs, pieces, day):
    """A skill shown in artworks by `day`: then only people outside may rate it (docs/AUTHORITY.md)."""
    return any(r.get('kind') == 'image' and _day(r['date']) <= day for r in recs) or any(p.get('rubric') == 'ap' and _day(p['date']) <= day for p in pieces)


def rated_works(pieces, day, visual=False):
    """({rubric: [(work, score)]}, number of works dropped because the raters disagree). Each work counts once
    (by `work` id, the latest rating wins); rubrics are kept apart."""
    kept = {}
    for p in sorted((p for p in pieces if _day(p['date']) <= day and p.get('own') in MINE
                     and (p.get('source') == 'outside' if visual or p.get('rubric') == 'ap' else True)), key=lambda p: (p['date'], str(p.get('work')))):
        kept[(p.get('rubric') == 'bench', p.get('work') if p.get('work') is not None else id(p))] = p      # a piece may have a rubric score and a position
    by, dropped = {}, 0
    for p in kept.values():
        v, _ = admit(p)
        if v is not None: by.setdefault(p.get('rubric', 'value'), []).append((p, v))
        elif len(p.get('scores') or []) >= 2: dropped += 1
    return by, dropped


def bench_at(pieces, day, visual=False, since=None):
    """(what the person's own essays show among graded samples, what essays written with an AI show), each a letter
    or None. Own essays decide. The others are held at C, a ceiling and not a finding, so they can only support a level."""
    ws = [] if visual else rated_works(pieces, day)[0].get('bench', [])
    own = [x for x in ws if x[0].get('own') != 'co']
    # currency: a position more than a year older than newer measured work or a newer judgement no longer decides
    if own and since and (_day(since) - max(_day(p['date']) for p, _ in own)).days > 365: own = []
    g = lambda xs: next((g for c, g in BENCH_CUT if lower_bound(xs, day) >= c), 'E') if xs else None
    return g(own), g([x for x in ws if x[0].get('own') == 'co'])


def quality_at(pieces, day, visual=False):
    """Blind quality on `day`, or None (pending). Works on different rubrics are never averaged together: artworks
    (AP) decide when there are 3 of them, otherwise written works (VALUE); fewer than 3 means that rubric cannot decide."""
    by, _ = rated_works(pieces, day, visual)
    for rubric in ('ap', 'value'):
        if len(by.get(rubric, [])) >= 3:
            lcb = lower_bound(by[rubric], day)
            for c, g in CUTS[rubric]:
                if lcb >= c: return g
            return 'F' if rubric == 'ap' else 'E'
    return None


def standard_at(stds, day):
    """The newest outside-standard result on or before `day` (standards.json), or None."""
    # an exam is not overruled by a later count or estimate: the strongest kind first, then the newest of it
    rank = {'official': 2, 'school': 1}
    xs = sorted((x for x in stds if _day(x['date']) <= day), key=lambda x: (rank.get(x['kind'], 0), x['date'], x['level']))
    return xs[-1] if xs else None


def leaf_level(recs, pieces, day, stds=()):
    x, e = standard_at(stds, day), expert_at(recs, day)
    vis = visual_at(recs, pieces, day)
    blind = quality_at(pieces, day, vis)
    if blind == 'F': blind = 'E'              # rated work exists, so the skill has been touched
    newer = [p['date'] for p in pieces if p.get('rubric') != 'bench' and _day(p['date']) <= day] if blind else []
    placed, helped = bench_at(pieces, day, vis, max(newer + ([e['date']] if e else []), default=None))
    if x and not ((e or placed or helped or blind) and x['kind'] in ('indicator', 'estimate')):
        # measured on its own scale (an exam, a graded syllabus): that result is the level
        g = x['level']
        return dict(g=g, cap=g, q=g, pending=False, plus=None, std=dict(name=x['standard'], result=x.get('result', '')))
    cap = cap_at(recs, day)
    if cap == 'F' and not placed and not helped: return dict(g='F', cap='F', q=None, pending=False, plus=None)
    floor, j = expert_floor(recs, day)
    below = bool(e and e['verdict'] == 'below')
    if placed:
        # 1. Compared with papers other people already graded: that position decides over a teacher's mark and over a
        # rubric score, because it is the only one tied to work outside this person's own class.
        return dict(g=placed, cap=placed, q=placed, pending=False, plus=None, placed=True, **(dict(judge=dict(j, blind=blind)) if j else {}))
    if helped and blind is None and GV(helped) > GV(floor) and not below:
        g = max(helped, course_cap(recs, day), key=GV)
        return dict(g=g, cap=g, q=g, pending=False, plus=None, placed=True, **(dict(judge=dict(j, blind=None)) if j else {}))
    if blind is None:
        if GV(floor) >= GV(cap) and floor != 'F':
            # 2. Nobody measured it, but a qualified person judged it at a known stage: it meets that stage.
            return dict(g=floor, cap=floor, q=floor, pending=False, plus=None, judge=dict(j, blind=None))
        return dict(g=cap, cap=cap, q=None, pending=True, plus=None)
    # 3. Three or more rated works. A judge at a lower stage cannot say more than that stage, so the scale may go higher;
    # it may not go below what a qualified person saw. Work judged to fall short stays at C or lower.
    if cap != 'E': cap = max(cap, min(blind, 'C' if below else 'B', key=GV), key=GV)
    g = max(min(cap, blind, key=GV), 'E', floor, key=GV)
    if j and GV(floor) > GV(blind): return dict(g=g, cap=floor, q=floor, pending=False, plus=None, judge=dict(j, blind=blind))
    plus = {'C': 'ext', 'D': 'time', 'E': 'ask'}.get(cap, 'ext') if GV(blind) > GV(g) else None
    return dict(g=g, cap=cap, q=blind, pending=False, plus=plus)


def _leaves_in_order(node, dom=None, out=None):
    out = [] if out is None else out
    dom = node.get('dom') or dom
    if node.get('t') == 'leaf':
        out.append((node, node.get('dom') or dom))
    for c in node.get('k', []) or []:
        _leaves_in_order(c, dom, out)
    return out


def _recount(node):
    if node.get('t') == 'leaf': return [node]
    L = []
    for c in node.get('k', []) or []: L += _recount(c)
    node['tot'] = len(L)
    node['lit'] = sum(1 for l in L if l.get('g', 'F') != 'F')
    if node.get('t') == 'branch':
        node['g'] = ORDER[max([GV(l.get('g', 'F')) for l in L] or [0])]
    return L


def _ref_lang(folder, recs):
    """The language folder whose leaf names the records use (records name skills in one language)."""
    want = {s for r in recs for s in r.get('skills', [])}
    best, hit = None, -1
    for lang in sorted(os.listdir(folder)):
        p = os.path.join(folder, lang, 'kd.json')
        if not os.path.isfile(p): continue
        names = {x for n, _ in _leaves_in_order(json.load(open(p, encoding='utf-8'))['tree']) for x in (n['n'], n.get('id'))}
        h = len(want & names)
        if h > hit or (h == hit and lang == 'en'): best, hit = lang, h
    return best


def compute_core(leaves, recs, rates, tnow, stds=()):
    from .guide import explain
    """leaves: [(name, aliases)] in order. Returns ({index: result or None}, unknown skill names)."""
    names = {}
    for i, (n, al) in enumerate(leaves):
        names.setdefault(n, i)
        for a in al or []: names.setdefault(a, i)
    by, pcs, unknown = {}, {}, set()
    for r in recs:
        for s_ in r.get('skills', []):
            if s_ in names: by.setdefault(names[s_], []).append(r)
            else: unknown.add(s_)
    for p in rates:
        for s_ in p.get('skills', []):
            if s_ in names: pcs.setdefault(names[s_], []).append(p)
            else: unknown.add(s_)
    sby = {}
    for x in stds:
        if x['skill'] in names: sby.setdefault(names[x['skill']], []).append(x)
        else: unknown.add(x['skill'])
    out = {}
    for i in range(len(leaves)):
        rs = sorted(by.get(i, []), key=lambda r: (r['date'], str(r.get('id'))))
        st = [x for x in sby.get(i, []) if x['date'][:10] <= tnow]
        if not rs and not st:
            out[i] = None
            continue
        tl, last, pt, lp = [], None, [], None
        for m in _months(_month(min([r['date'] for r in rs[:1]] + [x['date'] for x in st])), tnow[:7]):
            d = min(_end(m), _day(tnow))
            x = leaf_level(rs, pcs.get(i, []), d, st)
            if x['g'] != last: tl.append([m, x['g']]); last = x['g']
            if x['pending'] != lp: pt.append([m, int(x['pending'])]); lp = x['pending']
        now = leaf_level(rs, pcs.get(i, []), _day(tnow), st)
        out[i] = dict(now=now, tl=tl, pt=pt, recs=rs, why=explain(rs, pcs.get(i, []), _day(tnow), now, st))
    return out, sorted(unknown)


def compute(folder, ref_lang=None, known=None):
    """Return {leaf index: result} computed from records against the tree of the records' language."""
    recs, rates = load(folder, known)
    ref_lang = ref_lang or _ref_lang(folder, recs)
    KD = json.load(open(os.path.join(folder, ref_lang, 'kd.json'), encoding='utf-8'))
    # a record may name a skill by its name, an alias or its id; a name shared by two leaves must use the id
    nodes = [n for n, _ in _leaves_in_order(KD['tree'])]
    count = {}
    for n in nodes: count[n['n']] = count.get(n['n'], 0) + 1
    used = {s_ for r in recs + rates for s_ in r.get('skills', [])}
    amb = sorted(k for k, c in count.items() if c > 1 and k in used and not any(n.get('id') == k for n in nodes))
    if amb: raise ValueError('two leaves share this name, use the leaf id in the records: ' + ', '.join(amb))
    leaves = [(n.get('id') or n['n'], [n['n']] * (count[n['n']] == 1) + list(n.get('alias') or [])) for n in nodes]
    res, unknown = compute_core(leaves, recs, rates, min(known or '9999', KD['tnow'][:10]), load_standards(folder))
    for i, n in enumerate(nodes):          # a skill with its own scale is tested on it, not by handing in pieces
        if n.get('scale') == 'own' and res.get(i) and res[i]['why']: res[i]['why']['miss'] = [['scale', 0] if m[0] == 'works' else m for m in res[i]['why']['miss']]
    return res, unknown


def _pairing(folder, ref_lang, lang):
    """Leaf i of the reference language -> leaf of `lang`: by stable `id` when every leaf has one, else by order
    (the two trees must then have the same shape; validate checks the ids)."""
    A = _leaves_in_order(json.load(open(os.path.join(folder, ref_lang, 'kd.json'), encoding='utf-8'))['tree'])
    B = _leaves_in_order(json.load(open(os.path.join(folder, lang, 'kd.json'), encoding='utf-8'))['tree'])
    if all(n.get('id') for n, _ in A + B):
        pos = {n['id']: j for j, (n, _) in enumerate(B)}
        return {i: pos.get(n['id']) for i, (n, _) in enumerate(A)}
    return {i: i for i in range(min(len(A), len(B)))}


def guide_ok(folder):
    """Refuse broken goals, threads, traits and refs before anything is computed from them."""
    from . import guide
    recs, _ = load(folder); names = set()
    for l in os.listdir(folder):
        p = os.path.join(folder, l, 'kd.json')
        if os.path.isfile(p): names |= {x for n, _ in _leaves_in_order(json.load(open(p, encoding='utf-8'))['tree']) for x in [n['n'], n.get('id'), *(n.get('alias') or [])]}
    P = guide.problems(folder, names, set(raw_skills(folder)))
    if P: raise ValueError('; '.join(P[:6]))


def advance(folder):
    """`tnow` is the day of the newest record. When something newer was written down, move the map's "now" (and its
    list of months) there, so new work is never silently left out."""
    recs, _ = load(folder)
    new = max([r['date'][:10] for r in recs], default='')
    if new > (dt.date.today() + dt.timedelta(days=1)).isoformat(): raise ValueError(f'a record is dated {new}, in the future')
    for l in sorted(os.listdir(folder)):
        p = os.path.join(folder, l, 'kd.json')
        if not os.path.isfile(p): continue
        with open(p, encoding='utf-8') as f: K = json.load(f)
        if K['tnow'][:10] >= new: continue
        K['tnow'] = new
        if K.get('months'):
            y, m = map(int, K['months'][-1].split('-'))
            while f'{y}-{m:02d}' < new[:7]:
                m += 1
                if m > 12: y, m = y + 1, 1
                K['months'].append(f'{y}-{m:02d}')
        with open(p, 'w', encoding='utf-8') as f: json.dump(K, f, ensure_ascii=False)


def apply(folder, write=True):
    """Write the computed levels into kd.json of every language folder (write=False: only return what they should be)."""
    guide_ok(folder)
    want = {}
    recs, _ = load(folder)
    ref = _ref_lang(folder, recs)
    res, unknown = compute(folder, ref)
    langs = [l for l in sorted(os.listdir(folder)) if os.path.isfile(os.path.join(folder, l, 'kd.json'))]
    from . import guide
    t = guide._tr
    fixes, skills_of = corrections(folder), raw_skills(folder)
    vs = os.path.join(folder, 'views.json')
    show = json.load(open(vs, encoding='utf-8')).get('show_excerpts', True) if os.path.exists(vs) else True
    ref_leaves = [n for n, _ in _leaves_in_order(json.load(open(os.path.join(folder, ref, 'kd.json'), encoding='utf-8'))['tree'])]
    ref_names = [n.get('id') or n['n'] for n in ref_leaves]
    ref_alias = [[n['n']] + list(n.get('alias') or []) for n in ref_leaves]
    for lang in langs:
        p = os.path.join(folder, lang, 'kd.json')
        KD = json.load(open(p, encoding='utf-8'))
        new = max([r['date'][:10] for r in recs], default='')
        if new > KD['tnow'][:10]: P.append(f'{lang}: a record is dated {new} but the map stops at {KD["tnow"][:10]}, so it is not counted; run: python -m kmap levels')
        inv = {j: i for i, j in _pairing(folder, ref, lang).items() if j is not None}
        for j, (n, _) in enumerate(_leaves_in_order(KD['tree'])):
            r = res.get(inv.get(j))
            if not r:
                n['g'] = 'F'; n['tl'] = []
                for k in ('i', 'why0', 'e1', 'e2', 'en', 'w', 'pt'): n.pop(k, None)
                continue
            now, rs = r['now'], r['recs']
            n['g'], n['tl'], n['pt'], n['w'] = now['g'], r['tl'], r['pt'], t(dict(r['why'] or {}), lang)
            mine = [dict(d=c['date'][:10], why=t(c.get('why', ''), lang), out=bool(c.get('withdraw'))) for c in fixes if skills_of.get(c['id'], set()) & {ref_names[inv[j]], *ref_alias[inv[j]]}]
            if mine: n['w']['fix'] = mine
            i_old = n.get('i') or {}
            I = dict(cap=now['cap'], q=now['q'], f=now['g'], ev=len(rs), note=i_old.get('note', ''))
            if now['pending']: I['qs'] = 'pending'
            if now['plus']: I['plus'] = now['plus']
            if now.get('std'): I['std'] = t(now['std'], lang)
            if now.get('judge'): I['judge'] = t(now['judge'], lang)
            if now.get('placed'): I['placed'] = True
            n['i'] = I
            x = lambda r_: '' if not show else (('（不显示内容）' if lang == 'zh' else '(content not shown)') if r_.get('private') else (r_.get(f'excerpt_{lang}') or r_.get('excerpt', '')))
            if not rs:      # known only from an outside standard
                d0 = r['tl'][0][0]; x0 = t(now['std'], lang); t0 = x0['name'] + ' ' + x0['result']
                n['why0'] = n['e1'] = n['e2'] = [d0, t0.strip()]; n['en'] = 0
                continue
            n['why0'] = [rs[0]['date'][:10], x(rs[0])]
            n['e1'] = [rs[0]['date'][:10], x(rs[0])]
            n['e2'] = [rs[-1]['date'][:10], x(rs[-1])]
            n['en'] = len(rs)
        _recount(KD['tree'])
        here = [n for n, _ in _leaves_in_order(KD['tree'])]
        # the strongest list follows the levels just written: measured first, an unmeasured letter ranks as "did it"
        best = {}
        for n in here:
            k = (GV('D') if (n.get('i') or {}).get('qs') == 'pending' and GV(n['g']) > 2 else GV(n['g']), GV(n['g']))
            if k > best.get(n['n'], ((-1, -1), ''))[0]: best[n['n']] = (k, n['g'])
        if KD.get('strong'):
            KD['strong'] = [dict(x, g=best[x['n']][1]) if x.get('n') in best else x for x in KD['strong'] if isinstance(x, dict)]
            KD['strong'].sort(key=lambda x: best.get(x.get('n'), ((-1, -1), ''))[0], reverse=True)
        shown = {i: here[j]['n'] for j, i in inv.items() if j < len(here)}
        name_of = {}
        for i, (a, al) in enumerate(zip(ref_names, ref_alias)):
            for k in [a] + al: name_of.setdefault(k, (i, shown.get(i, a)))
        KD['now'] = guide.page_data(folder, lang, res, name_of, KD['tnow'], len(fixes), {r['id'] for r in recs})
        by_month = {}
        for d in guide.practices(recs).values(): by_month[d[:7]] = by_month.get(d[:7], 0) + 1
        KD['practice'] = dict(sorted(by_month.items()))
        if hand_made(folder):
            from . import refresh
            texts, arch = refresh.extras(folder, lang); last = {}
            for r_ in recs:
                for s_ in r_['skills']: last[s_] = max(last.get(s_, ''), r_['date'][:7])
            refresh.refresh(KD, lang, texts, arch, {ref_names[i]: last[k] for k, (i, _) in name_of.items() if k in last})
            if arch is not None: want[lang + '/arch'] = arch
            if arch is not None and write: json.dump(arch, open(os.path.join(folder, lang, 'arch.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        want[lang] = KD
        if write: json.dump(KD, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return unknown if write else want


def raw_skills(folder):
    """id -> every skill the record or rating named, before or after its corrections."""
    out = {}
    for f in ('records.jsonl', 'ratings.json'):
        p = os.path.join(folder, f)
        if not os.path.exists(p): continue
        xs = [json.loads(x) for x in open(p, encoding='utf-8') if x.strip()] if f.endswith('l') else json.load(open(p, encoding='utf-8'))
        for r in xs: out.setdefault(r.get('id') or r.get('work'), set()).update(r.get('skills', []))
    for c in corrections(folder): out.setdefault(c['id'], set()).update((c.get('set') or {}).get('skills', []))
    return out


def hand_made(folder):
    """True when the view files were written by another exporter and not by `kmap views`."""
    return not os.path.exists(os.path.join(folder, 'views.json')) and any(os.path.exists(os.path.join(folder, l, 'arch.json')) for l in ('zh', 'en'))


def correct(folder, cid, date, why, sets=None, withdraw=None):
    """Add one correction, recompute, and return what changed: [(skill, before, after)]."""
    b, _ = compute(folder)
    c = dict(id=cid, date=date, why=why)
    if withdraw is not None: c['withdraw'] = withdraw
    bad = [k for k in sets or {} if k not in REC_SET + RATE_SET]
    if bad: raise ValueError('cannot correct ' + ', '.join(bad) + '; possible: ' + ', '.join(REC_SET + ('scores', 'context')))
    if not b: raise ValueError('nothing to correct')
    if sets: c['set'] = sets
    p = os.path.join(folder, 'corrections.jsonl')
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    with open(p, 'w', encoding='utf-8') as f: f.write(old + ('' if not old or old.endswith('\n') else '\n') + json.dumps(c, ensure_ascii=False) + '\n')
    try:
        a, unknown = compute(folder)
        if unknown: raise ValueError('not a leaf: ' + ', '.join(unknown))
        if hand_made(folder): apply(folder)          # summaries written elsewhere: only their author can rebuild them
        else:
            from .views import build
            build(folder)                # summaries follow too
    except (ValueError, KeyError, TypeError, AttributeError):
        with open(p, 'w', encoding='utf-8') as f: f.write(old)
        if not old: os.remove(p)
        raise
    ref = _ref_lang(folder, load(folder)[0])
    names = [n['n'] for n, _ in _leaves_in_order(json.load(open(os.path.join(folder, ref, 'kd.json'), encoding='utf-8'))['tree'])]
    show = lambda r: 'F' if not r else r['now']['g'] + (' (not measured)' if r['now']['pending'] else '')
    return [(names[i], show(b.get(i)), show(a.get(i))) for i in range(len(names)) if show(b.get(i)) != show(a.get(i))]


def verify(folder):
    """Problems where kd.json disagrees with what the records give (empty when there are no records)."""
    if not os.path.exists(os.path.join(folder, 'records.jsonl')): return []
    recs, _ = load(folder)
    ref = _ref_lang(folder, recs)
    res, unknown = compute(folder, ref)
    from .guide import _tr as t_
    P = [f'records name a skill that is not a leaf: {s_}' for s_ in unknown]
    for lang in sorted(os.listdir(folder)):
        p = os.path.join(folder, lang, 'kd.json')
        if not os.path.isfile(p): continue
        KD = json.load(open(p, encoding='utf-8'))
        new = max([r['date'][:10] for r in recs], default='')
        if new > KD['tnow'][:10]: P.append(f'{lang}: a record is dated {new} but the map stops at {KD["tnow"][:10]}, so it is not counted; run: python -m kmap levels')
        inv = {j: i for i, j in _pairing(folder, ref, lang).items() if j is not None}
        for j, (n, _) in enumerate(_leaves_in_order(KD['tree'])):
            r = res.get(inv.get(j))
            want = r['now']['g'] if r else 'F'
            I = n.get('i') or {}
            if n.get('g', 'F') != want:
                P.append(f'{lang}: {n["n"]}: shows {n.get("g")}, records give {want}')
            elif r and [list(x)[:2] for x in n.get('tl') or []] != r['tl']:
                P.append(f'{lang}: {n["n"]}: timeline differs from what the records give')
            elif r and (I.get('cap') != r['now']['cap'] or (I.get('qs') == 'pending') != r['now']['pending']
                        or I.get('plus') != r['now']['plus'] or I.get('std') != t_(r['now'].get('std'), lang) or bool(I.get('placed')) != bool(r['now'].get('placed')) or I.get('judge') != t_(r['now'].get('judge'), lang)):
                P.append(f'{lang}: {n["n"]}: panel (cap, quality pending, "+") differs from what the records give')
    if not P and os.path.exists(os.path.join(folder, 'views.json')):
        from .views import differences
        return differences(folder)
    if not P:
        # everything else kmap computes must also be what the evidence gives, and must be there
        got = apply(folder, write=False)
        for lang, W in got.items():
            if lang.endswith('/arch'):
                if json.load(open(os.path.join(folder, lang + '.json'), encoding='utf-8')) != json.loads(json.dumps(W)): P.append(f'{lang}.json: a text differs from the levels; run kmap levels again')
                continue
            K = json.load(open(os.path.join(folder, lang, 'kd.json'), encoding='utf-8')); W = json.loads(json.dumps(W))
            for a, b in zip(_leaves_in_order(K['tree']), _leaves_in_order(W['tree'])):
                k = next((k for k in ('i', 'pt', 'w', 'e1', 'e2', 'en') if a[0].get(k) != b[0].get(k)), None)
                if k: P.append(f'{lang}: {a[0]["n"]}: {k} is missing or differs from the evidence; run kmap levels (or views) again')
            P += [f'{lang}: {k} is missing or differs from the evidence; run kmap levels (or views) again' for k in (sorted(set(K) | set(W)) if hand_made(folder) else ('now', 'practice', 'strong')) if K.get(k) != W.get(k)]
    return P

TYPE = {'arg': 'argue', 'read': 'read', 'create': 'create', 'do': 'do', 'ask': 'ask', 'self': 'reflect', 'art': 'create'}
REG = {'deliberate': 'careful', 'casual': 'casual', 'venting': 'venting', 'dispute': 'casual', 'fragment': 'casual'}


def stage_of(r):
    """Education stage of a course from its level text ("Grade 11", "College Year 1") and name."""
    t = f"{r.get('level', '')} {r.get('course', '')}".lower()
    if any(w in t for w in ('graduate school', 'master', 'phd', '研究生', '硕士', '博士')): return 'graduate'
    if any(w in t for w in ('college', 'university', 'undergrad', 'freshman year of college', '大学', '本科')) or t.split()[:1] == ['ap'] or ' ap ' in t: return 'college'
    if any(w in t for w in ('grade 6', 'grade 7', 'grade 8', 'grade 9', 'middle', 'elementary', '初中', '小学')): return 'lower'
    return 'upper'


# a written result that says the course was passed; anything else (Absent, Incomplete, not yet published) is not one
PASS = re.compile(r'([A-D][+-]?|A\*|P|S|Pass(ed)?|Credit|Distinction|Merit|Satisfactory|Proficient|Extending|合格|通过|良好?|优秀?)$', re.I)
FAIL = re.compile(r'(F|E|U|fail(ed)?|unsatisfactory|不及格|不合格)$', re.I)       # absent, incomplete, TBD...: no result, so no evidence


def passed(r, mark):
    if r.get('pct') is not None: return r['pct'] >= mark
    return bool(PASS.match((r.get('letter') or '').strip()))


def from_pipeline(records, skills_of, labels_dir, pool, done, cfg, leaf_dom, reflection_skills, offsets):
    """kmap's own pipeline -> the same records.jsonl / ratings.json an AI agent writes, so both go through
    one rule set. Judgements come from the raters' majority labels; nothing is decided here."""
    import collections
    from .vote import vote
    from .rate import who
    from .estimate import GROUP
    L = [json.load(open(os.path.join(labels_dir, f), encoding='utf-8')) for f in sorted(os.listdir(labels_dir)) if f.endswith('.json')]
    recs, rates, N = [], [], len(L)
    for r in records:
        sk = [s for s in skills_of.get(r['id'], []) if s in leaf_dom]
        if not sk: continue
        show = (cfg or {}).get('show_excerpts', False)
        base = dict(id=r['id'], date=r['date'][:10], skills=sk, excerpt=(r.get('title') or '')[:120] if show else '', source=r.get('source', ''), kind=r['kind'], made=int(done.get(r['id'], 0)))
        if r['kind'] == 'grade':
            if r.get('pct') is None and not (PASS.match((r.get('letter') or '').strip()) or FAIL.match((r.get('letter') or '').strip())):
                continue                     # a course row with no result is not evidence of anything
            recs.append(dict(base, type='do', own='own', register='careful',
                             pct=r.get('pct'), letter=r.get('letter') or '', level=r.get('level') or '', task=r.get('task') or '', course=r.get('course') or '', item=(r.get('item') or '') if show else '',
                             outside=dict(kind='grade', by=(r.get('course') or 'school') if show else 'course ' + str(r['id']), stage=stage_of(r),
                                          passed=passed(r, (cfg or {}).get('pass_mark', 60)))))
            continue
        if r['kind'] == 'image':
            st = r.get('status') or vote([v.get(r['id'], {}).get('status') for v in L if isinstance(v.get(r['id']), dict)], 'status')[0]
            base['made'] = 2 if st == 'finished' else 1
            recs.append(dict(base, type='create', own='own', status=st or 'unknown', register='careful' if st == 'finished' else 'exercise'))
            continue
        rs = [v[r['id']] for v in L if v.get(r['id'])]
        ty = TYPE.get(vote([x.get('type') for x in rs], 'type', N)[0] or 'ask', 'do')
        if not done.get(r['id'], 1): ty = 'ask'
        own, split = vote([who(x) for x in rs], 'who', N) if rs else ('unknown', False)
        if split: base['disputed'] = ['own']
        if base['made'] and ty in ('create', 'argue') and vote([int((x.get('done') or 0) >= 2) for x in rs], 'done', N)[0]: base['made'] = 2
        recs.append(dict(base, type=ty, own=own, register=REG.get(vote([x.get('reg') for x in rs], 'reg')[0] or 'casual', 'casual')))
    for e in (cfg or {}).get('external', []):
        recs.append(dict(id='ext-' + e['skill'] + e['date'], date=e['date'][:10], skills=[e['skill']], type='do', own='own',
                         register='careful', outside=dict(kind='comment', by=e.get('note', '') if (cfg or {}).get('show_excerpts', False) else 'outside judgement', verdict='meets', stage=e.get('stage') or {'E': 'lower', 'D': 'lower', 'C': 'upper', 'B': 'college'}.get(e.get('level', 'C'), 'graduate')),
                         excerpt=e.get('note', '') if (cfg or {}).get('show_excerpts', False) else ''))
    # (No blanket "a skill with artworks ignores its writing": quality_at picks the rubric per day, so a later
    # artwork cannot erase earlier evidence.)
    for p in pool:
        if p['kind'] == 'grade' or p.get('reg') != 'deliberate': continue
        if p['kind'] == 'image' and p.get('status') != 'finished': continue
        rs = [v[p['id']] for v in L if v.get(p['id']) and v[p['id']].get('score') is not None]
        if p['kind'] == 'image':
            continue
        if p.get('type') == 'ask' or (p.get('type') == 'do' and not done.get(p['id'])): continue      # a question or a plan is not a work
        ok = (cfg or {}).get('allowed') or {}
        sk = [s for s in p['skills'] if (p.get('type') != 'self' or s in reflection_skills)
              and (leaf_dom.get(s) not in ok or GROUP.get(p.get('type')) in ok[leaf_dom[s]])]
        if sk and len(rs) >= 2:
            rates.append(dict(work=p['id'], date=p['date'][:10], skills=sk, rubric='value', own=p.get('own', 'own'), kind=p.get('type'), scores=[x['score'] for x in rs]))
    return recs, rates


def write(folder, recs, rates):
    with open(os.path.join(folder, 'records.jsonl'), 'w', encoding='utf-8') as f:
        for r in recs: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    json.dump(rates, open(os.path.join(folder, 'ratings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
