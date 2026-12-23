"""What the page needs beyond a letter: why this level, what is missing, what to do about a chosen goal, and
where you stopped. Everything here is computed from the evidence and from what the person chose; nothing here
changes a level (levels.py is the only place that does).

Optional files in the data folder (docs/DATA.md): goals.json, threads.json, traits.json, refs.json.
"""
import json, os
from . import levels as L

RUBRIC_NEXT = {'value': [('D', 1.0), ('C', 1.5), ('B', 2.5), ('A', 3.5)], 'ap': [('E', 1.5), ('D', 2.5), ('C', 3.5), ('B', 4.5)]}
CAUSES = ('knowledge', 'understanding', 'judgement', 'skill', 'experience', 'stability', 'evidence', 'time', 'environment', 'unknown')
ROW_CAUSE = ('understanding', 'knowledge', 'judgement', 'judgement', 'understanding')     # VALUE Critical Thinking rows: explanation, evidence, assumptions, position, conclusions
ASKED = ('done', 'changed', 'worked', 'new', 'self_view', 'worth')                        # what a finished try is asked
RESULTS = ('expected', 'opposite', 'split')


def _read(folder, name, default):
    p = os.path.join(folder, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def letter(rubric, v):
    for c, g in L.CUTS[rubric]:
        if v >= c: return g
    return 'F' if rubric == 'ap' else 'E'


def practices(recs, day=None):
    """Distinct things the person actually did. One event counts once however many skills, photos or notes it has:
    records that share `practice` (or, failing that, `work`) are the same event."""
    out = {}
    for r in recs:
        if r.get('type') not in L.DOING or r.get('own') not in L.MINE or r.get('register') == 'venting' or (r.get('register') == 'casual' and r['type'] in ('argue', 'read')): continue
        o = r.get('outside')
        if isinstance(o, dict): continue        # a grade, a comment, a letter: what someone said about the work, not another piece of work
        if day and L._day(r['date']) > day: continue
        k = r.get('practice') or r.get('work') or r.get('id')
        out[k] = min(out.get(k, '9999'), r['date'][:10])
    return out


def explain(recs, pieces, day, now, stds=()):
    """Why the skill has its level: the works behind it, the latest and the best, how firmly the level is held,
    and the gap to the next level. `now` is leaf_level's result for the same day."""
    g = now['g']
    if g == 'F': return None
    vis = L.visual_at(recs, pieces, day)
    W, dropped = L.rated_works(pieces, day, vis)
    B = [x for x in W.pop('bench', []) if not vis]
    rub = 'ap' if len(W.get('ap', [])) >= 3 else 'value' if len(W.get('value', [])) >= 3 else ('ap' if len(W.get('ap', [])) >= len(W.get('value', [])) and W.get('ap') else 'value')
    ws = [dict(id=str(p.get('work')), d=p['date'][:10], v=round(v, 2), g=letter(rub, v), c=p.get('context'), **(dict(raw=round(sum(p['raw']) / len(p['raw']), 2)) if p.get('raw') and not isinstance(p['raw'][0], list) else {})) for p, v in sorted(W.get(rub, []), key=lambda x: (x[0]['date'], str(x[0].get('work'))))]
    out = dict(pr=len(practices(recs, day)), basis='standard' if now.get('std') else 'bench' if now.get('placed') else 'judge' if now.get('judge') and L.stage_letter(now['judge']['stage']) == g and (now['judge'].get('blind') is None or L.GV(now['judge']['blind']) < L.GV(g)) else 'pending' if now['pending'] else 'rubric')
    if ws:
        best = max(ws, key=lambda w: (w['v'], w['d']))
        out.update(rub=rub, n=len(ws), last=ws[-1], best=best)
        if out['basis'] == 'rubric':
            hit = [w for w in ws if L.GV(w['g']) >= L.GV(g)]
            ctx = {w['c'] for w in hit if w['c']}
            out['stage'] = 'across' if len(ctx) >= 2 else 'again' if len(hit) >= 2 else 'first'
            out['hit'] = len(hit)
        if len(ws) >= 3: out['v'] = round(L.lower_bound(W[rub], day), 2)
    if dropped: out['split'] = dropped
    if g == 'D' and now['pending'] and not out['pr'] and any(r.get('own') == 'ai' for r in recs): out['basis'] = 'ai'
    if now['pending'] and L.course_cap(recs, day) == g and g != 'F': out['basis'] = 'course'
    if B:
        B.sort(key=lambda x: (x[0]['date'], str(x[0].get('work'))))
        out['bench'] = [dict(id=str(p.get('work')), d=p['date'][:10], v=v, g=letter('bench', v), co=p.get('own') == 'co', beat=p.get('beat')) for p, v in B]
        if out['basis'] == 'bench':
            own = [x for x in out['bench'] if not x['co']] or out['bench']
            hit = [x for x in own if L.GV(x['g']) >= L.GV(g)]
            out['hit'], out['stage'] = len(hit), 'again' if len(hit) >= 2 else 'first'
    # when the sources do not say the same, say so: what each one gives, never an average
    differ = []
    blind, e, fl = L.quality_at(pieces, day, vis), L.expert_at(recs, day), L.expert_floor(recs, day)
    if out['basis'] in ('bench', 'judge', 'standard') and blind not in (None, g): differ.append(['rubric', blind])
    if fl[1] and out['basis'] in ('bench', 'rubric', 'standard') and fl[0] != g: differ.append(['judge', fl[0]])
    own = [b for b in out.get('bench', []) if not b['co']]
    if own and out['basis'] != 'bench' and own[-1]['g'] != g: differ.append(['bench', own[-1]['g']])
    held = bool(e and e['verdict'] == 'below' and out['basis'] == 'rubric' and L.GV(now['q'] or 'F') > L.GV(g))       # good scores, but someone qualified said it falls short
    if e and e['verdict'] == 'below' and (held or out['basis'] == 'bench' and L.GV(g) >= L.GV('C')): differ.append(['fell', e['by']])
    if differ: out['differ'], out['held'] = differ, held
    if e and out['basis'] == 'judge' and fl[1]: e = dict(fl[1], verdict='meets')      # the judgement the level rests on comes first
    if e:
        out['said'] = dict(e)
        new = max((r for r in recs if L._expert(r) and L._day(r['date']) <= day), key=lambda r: r['date'])
        if L._expert(new) != e['verdict']: out['said2'] = dict(verdict=L._expert(new), by=new['outside'].get('by', ''), date=new['date'][:10], stage=new['outside'].get('stage') or 'upper')
    # what is missing, in the order that settles most
    miss = []
    if dropped: miss.append(['split', dropped])
    if out['basis'] == 'ai': miss.append(['own', 0])
    elif out['basis'] in ('pending', 'course'):
        if g == 'E': miss.append(['do', 0])
        else: miss.append(['judge', 0] if vis else ['works', max(1, 3 - len(ws))])
    elif out['basis'] == 'rubric':
        if e and e['verdict'] == 'below' and L.GV(now['q']) >= L.GV('C'): miss.append(['below', e['by']])
        nxt = next(((n, c) for n, c in RUBRIC_NEXT[rub] if L.GV(n) > L.GV(g)), None)
        if nxt and not held and g != 'B' and L.GV(nxt[0]) <= L.GV('B'):
            miss.append(['score', nxt[0], nxt[1], round(L.lower_bound(W[rub], day), 2)])
        elif g == 'B': miss.append(['body', 0])
    elif out['basis'] == 'judge': miss.append(['body', 0] if g == 'B' else ['higher', 0] if vis else ['works', max(1, 3 - len(ws))])
    elif out['basis'] == 'bench': miss.append(['body', 0] if g == 'B' else ['above', 0])
    # the weakest row says something only for the five Critical Thinking rows, and only when it is clearly the lowest
    rows = [x for p, _ in W.get('value', [])[-3:] if p.get('rows') == 'critical' for x in p.get('scores') or [] if isinstance(x, list) and len(x) == 5]
    if rows:
        m = sorted((sum(r[i] for r in rows) / len(rows), i) for i in range(5))
        if m[1][0] - m[0][0] >= 0.25: out['weak'] = m[0][1]
    out['miss'] = miss
    return out


def need_state(want, r):
    """One skill a goal needs, against what the evidence shows."""
    if not r or r['now']['g'] == 'F': return 'none'
    now, w = r['now'], r.get('why') or {}
    if now['g'] == 'E' and w.get('basis') not in ('rubric', 'bench', 'standard', 'judge'): return 'none'
    if now['pending']: return 'untested'
    if w.get('split') and L.GV(now['g']) < L.GV(want): return 'split'
    return 'met' if L.GV(now['g']) >= L.GV(want) else 'below'


def cause_of(x, state, r):
    """Why the gap is there. The person's own finding (`cause` in goals.json) comes first; otherwise only what the
    evidence shows, and `unknown` when it shows nothing. Never guessed."""
    if state == 'met': return None
    if x.get('cause'): return x['cause']
    if state in ('split', 'untested'): return 'evidence'
    if state == 'none': return 'experience'
    w = (r or {}).get('why') or {}
    if w.get('held'): return 'unknown'             # a qualified person said it falls short: read what they said first
    best = max([b['g'] for b in w.get('bench', []) if not b['co']] + ([w['best']['g']] if w.get('best') else []), key=L.GV, default='F')
    if L.GV(best) >= L.GV(x['level']): return 'stability'          # reached once, not held
    return ROW_CAUSE[w['weak']] if 'weak' in w else 'unknown'


# which gap is worth handling first: settle a disagreement, then look at work that already exists, then practise
ORDER_ = {'split': 0, 'untested': 1, 'below': 2, 'none': 3, 'met': 4}


def goal_view(goal, res_by_name):
    """Gaps and next step of one goal. The evidence is the same for every goal; only the question changes."""
    needs = []
    for x in goal.get('needs', []):
        r = res_by_name.get(x['skill'])
        st = need_state(x['level'], r)
        needs.append(dict(skill=x['skill'], want=x['level'], have=r['now']['g'] if r else 'F', state=st, cause=cause_of(x, st, r), cwhy=x.get('cause_why', '') if x.get('cause') else ''))
    tried = sorted(goal.get('tried', []), key=lambda t: t['date'])
    last = tried[-1] if tried else None
    gap = min((n for n in needs if n['state'] != 'met'), key=lambda n: (ORDER_[n['state']], L.GV(n['have']) - L.GV(n['want'])), default=None)
    # the last real result decides the kind of step; without one, the gap does
    if not last: act = gap['state'] if gap else 'met'
    elif last.get('worth') == 'no': act = 'rechoose'
    elif last.get('done') == 'no': act = 'smaller'
    elif last.get('worked') == 'no': act = 'switch'
    else: act = {'expected': 'elsewhere', 'opposite': 'locate', 'split': 'conditions'}[last['result']]
    failed = {t_.get('option') or goal.get('chosen') for t_ in tried if t_.get('worked') == 'no'}
    if act == 'switch' and not any(o.get('id') not in failed for o in goal.get('options', [])): act = 'think'
    ops = [dict(o, on=o.get('id') == goal.get('chosen') and o.get('id') not in failed, failed=o.get('id') in failed) for o in goal.get('options', [])]
    return dict(id=goal['id'], n=goal['name'], why=goal.get('why', ''), done=goal.get('done_when', ''), needs=needs, gap=gap, act=act,
                step=goal.get('step') or None, last=last, ask=[k for k in ASKED if last and not last.get(k)], asks=goal.get('asks', []), cost=goal.get('cost', ''),
                rel=goal.get('relates', []), ops=ops, cwhy=goal.get('chosen_why', ''))


def trait_view(t):
    """A label with its evidence: seen, seen otherwise, unknown. Unknown is never counted as a failure."""
    f, a, u = (len(t.get(k, [])) for k in ('for', 'against', 'unknown'))
    n = f + a + u
    return dict(n=t['name'], scope=t.get('scope', ''), f=f, a=a, u=u, test=t.get('test', ''),
                fi=t.get('for', []), ai=t.get('against', []), ui=t.get('unknown', []),
                lo=round(f / n, 3) if n else None, hi=round((f + u) / n, 3) if n else None)


def changes(leaves, res, tnow, months=6, top=5):
    """The latest level changes, newest first: [month, skill index, from, to]."""
    y, m = int(tnow[:4]), int(tnow[5:7]) - months
    while m < 1: y, m = y - 1, m + 12
    lo = f'{y:04d}-{m:02d}'
    out = []
    for i, r in res.items():
        if not r: continue
        if (r.get('why') or {}).get('basis') == 'ai': continue            # what an AI wrote is not a change in the person
        first = {m for (m, p), q in zip(r['pt'][1:], r['pt']) if q[1] and not p}      # the month it was measured for the first time
        for a, b in zip([['', 'F']] + r['tl'], r['tl']):
            if b[0] >= lo and L.GV(b[1]) >= L.GV('D'): out.append([b[0], i, a[1], b[1], int(b[0] in first)])
    out.sort(key=lambda x: (x[0], L.GV(x[3]), -x[1]), reverse=True)
    return out[:top]


def problems(folder, names, ids):
    """Mistakes in the optional files (for `kmap check`)."""
    P = []
    G = _read(folder, 'goals.json', None)
    if G is not None:
        gs = G.get('goals', [])
        gid = [g.get('id') for g in gs]
        if len(set(gid)) != len(gid): P.append('goals.json: two goals share one id')
        if G.get('current') and G['current'] not in gid: P.append(f'goals.json: current goal {G["current"]!r} is not in goals')
        for g in gs:
            if not g.get('name'): P.append(f'goals.json: goal {g.get("id")!r} has no name')
            for x in g.get('needs', []):
                if x.get('skill') not in names: P.append(f'goals.json: {g["id"]}: {x.get("skill")!r} is not a leaf')
                if x.get('cause') and x['cause'] not in CAUSES: P.append(f'goals.json: {g["id"]}: cause must be one of {", ".join(CAUSES)}')
                if x.get('cause') and not x.get('cause_why'): P.append(f'goals.json: {g["id"]}: {x.get("skill")}: a cause needs cause_why, what shows it')
                if x.get('level') not in ('D', 'C', 'B', 'A', 'S'): P.append(f'goals.json: {g["id"]}: level must be D to S')
            for t in g.get('tried', []):
                if t.get('done') not in (None, 'yes', 'part', 'no') or t.get('worked') not in (None, 'yes', 'no', 'unsure') or t.get('worth') not in (None, 'yes', 'no', 'unsure'):
                    P.append(f'goals.json: {g["id"]}: done is yes, part or no; worked and worth are yes, no or unsure')
                if not (t.get('done') == 'no' and not t.get('result')) and t.get('result') not in RESULTS: P.append(f'goals.json: {g["id"]}: result must be one of {", ".join(RESULTS)}')
                for m in t.get('measures', []):
                    if not all(isinstance(m.get(k), (int, float)) for k in ('before', 'after')) or not m.get('name'): P.append(f'goals.json: {g["id"]}: a measure needs a name and two numbers, before and after')
                if t.get('option') and t['option'] not in [o.get('id') for o in g.get('options', [])]: P.append(f'goals.json: {g["id"]}: tried names a missing option {t["option"]!r}')
                if t.get('record') and t['record'] not in ids: P.append(f'goals.json: {g["id"]}: tried points to a missing record {t["record"]!r}')
            oid = [o.get('id') for o in g.get('options', [])]
            for o in g.get('options', []):
                if not (o.get('id') and o.get('do') and o.get('good') and o.get('bad')): P.append(f'goals.json: {g["id"]}: every option needs id, do, good and bad')
            if g.get('chosen') and (g['chosen'] not in oid or not g.get('chosen_why')): P.append(f'goals.json: {g["id"]}: chosen must name an option and needs chosen_why')
            for q in g.get('relates', []):
                if q.get('id') not in gid: P.append(f'goals.json: {g["id"]}: relates to a missing goal {q.get("id")!r}')
            s = g.get('step')
            if s and not (s.get('do') and s.get('why') and s.get('if_yes') and s.get('if_no')):
                P.append(f'goals.json: {g["id"]}: a step needs do, why, if_yes and if_no')
    for t in _read(folder, 'threads.json', []):
        for k in ('id', 'title', 'last', 'question', 'next'):
            if not t.get(k): P.append(f'threads.json: {t.get("id")!r}: {k} is missing')
    for t in _read(folder, 'traits.json', []):
        miss = [i for k in ('for', 'against', 'unknown') for i in t.get(k, []) if i not in ids]
        if not t.get('name') or not t.get('scope'): P.append('traits.json: every trait needs a name and a scope')
        if not t.get('for'): P.append(f'traits.json: {t.get("name")!r} has no supporting record')
        if miss: P.append(f'traits.json: {t.get("name")!r} points to missing records: {", ".join(map(str, miss[:3]))}')
        both = set(t.get('for', [])) & set(t.get('against', []))
        if both: P.append(f'traits.json: {t.get("name")!r}: a record cannot be both for and against: {sorted(both)[0]}')
    for s, xs in _read(folder, 'refs.json', {}).items():
        if s not in names: P.append(f'refs.json: {s!r} is not a leaf')
        for x in xs:
            if not (x.get('level') and x.get('name')): P.append(f'refs.json: {s}: a reference needs a level and a name')
    return P


def _tr(x, lang):
    """`{"en": .., "zh": ..}` -> the text of `lang`; plain text stays as it is."""
    if isinstance(x, dict) and set(x) <= {'en', 'zh'} and x: return x.get(lang) or next(iter(x.values()))
    if isinstance(x, dict): return {k: _tr(v, lang) for k, v in x.items()}
    if isinstance(x, list): return [_tr(v, lang) for v in x]
    return x


def page_data(folder, lang, res, name_of, tnow, fixes, alive):
    """The `now` block of kd.json for one language. name_of: reference leaf name/id -> (index, name in `lang`)."""
    G, T, R, F = (_tr(_read(folder, n, d), lang) for n, d in (('goals.json', {}), ('threads.json', []), ('traits.json', []), ('refs.json', {})))
    # one entry per leaf first, so a duplicate alias cannot hide it
    by = {k: res.get(i) for k, (i, _) in name_of.items()}
    sh = lambda s: name_of[s][1] if s in name_of else s
    goals = []
    for g in G.get('goals', []):
        v = goal_view(g, by)
        for n in v['needs']: n['skill'] = sh(n['skill'])
        goals.append(v)
    threads = sorted((dict(t, skills=[sh(s) for s in t.get('skills', [])]) for t in T if t.get('status', 'open') == 'open'), key=lambda t: t['last'], reverse=True)
    nm = {i: n for i, n in name_of.values()}
    titles = {}
    f = os.path.join(folder, 'records.jsonl')
    if os.path.exists(f):
        for ln in open(f, encoding='utf-8'):
            if not ln.strip(): continue
            r = json.loads(ln)
            if r.get('title') and not r.get('private'): titles[r['id']] = r.get('title_' + lang) or _tr(r['title'], lang)
    placed = {str(b['id']) for r in res.values() if r for b in (r.get('why') or {}).get('bench', [])}
    return dict(titles={k: v for k, v in titles.items() if k in placed}, current=G.get('current'), goals=goals, threads=threads, traits=[x for x in (trait_view(dict(t, **{k: [i for i in t.get(k, []) if i in alive] for k in ('for', 'against', 'unknown')})) for t in R) if x['f']],
                changes=[[m, nm.get(i, ''), a, b, f] for m, i, a, b, f in changes(None, res, tnow)],
                refs={sh(s): v for s, v in F.items()}, fixes=fixes)
