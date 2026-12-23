"""Build every view file from the evidence, in every language: `python -m kmap views --data mydata`.

The producer (an AI agent, or kmap's own pipeline) only labels the material: a tree and tnow in <lang>/kd.json,
records.jsonl, and what it has of ratings, standards and guide files. Summaries, strengths, combinations, forecasts, the
grade axis and the default plan all come from here, so the same labels give the same page whoever made them.
"""
import json, os, shutil, tempfile
from . import levels as L, estimate, shell_export
from .guide import _tr

KEEP = ('n', 'id', 'dom', 'alias', 'decay', 'scale')
TY = {'argue': 'arg', 'reflect': 'self'}
REG = {'careful': 'deliberate'}


def _skeleton(n):
    d = {k: n[k] for k in KEEP if n.get(k)}
    if n.get('t') == 'leaf': d['t'] = 'leaf'
    else:
        d.pop('id', None)
        d['k'] = [_skeleton(c) for c in n.get('k') or []]
    return d


def _ld(p, default=None):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


FILES = ('kd', 'card', 'evx', 'fore', 'arch', 'grades')


def build(folder, settings=None):
    """Build in a copy and swap the result in only when everything worked: a mistake in the data never leaves half a map."""
    tmp = tempfile.mkdtemp(prefix='kmap_')
    try:
        t = os.path.join(tmp, 'data'); shutil.copytree(folder, t, ignore=shutil.ignore_patterns('history', '*.tmp'))
        unknown = _build(t, settings)
        for d, _, fs in os.walk(t):
            for f in fs:
                dst = os.path.join(folder, os.path.relpath(os.path.join(d, f), t))
                if f.endswith(('.json', '.jsonl')): shutil.copyfile(os.path.join(d, f), dst)
        return unknown
    finally: shutil.rmtree(tmp, ignore_errors=True)


def differences(folder):
    """View files that are not what the evidence gives."""
    tmp = tempfile.mkdtemp(prefix='kmap_')
    try:
        t = os.path.join(tmp, 'data'); shutil.copytree(folder, t, ignore=shutil.ignore_patterns('history', '*.tmp')); _build(t)
        out = []
        for l in ('zh', 'en'):
            for f in FILES:
                a, b = (_ld(os.path.join(x, l, f + '.json')) for x in (folder, t))
                if a != b:
                    keys = [k for k in (b or {}) if (a or {}).get(k) != b[k]][:3] if isinstance(b, dict) else []
                    out.append(f'{l}/{f}.json is not what the evidence gives' + (f' ({", ".join(keys)})' if keys else '') + '; run kmap views again')
        return out
    finally: shutil.rmtree(tmp, ignore_errors=True)


def _build(folder, settings=None):
    """settings (kept in views.json): directions, plan, grade_scale, think_domain, show_excerpts, anchors..."""
    sp = os.path.join(folder, 'views.json')
    if settings is not None: json.dump(settings, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    elif not os.path.exists(sp): json.dump({}, open(sp, 'w'))
    cfg = _ld(sp, {})
    show = cfg.get('show_excerpts', True)
    langs = [l for l in ('zh', 'en') if os.path.isfile(os.path.join(folder, l, 'kd.json'))]
    if not langs: raise ValueError('no zh/kd.json or en/kd.json with a tree')
    recs, rates = L.load(folder)
    ref = L._ref_lang(folder, recs) or langs[0]
    # every leaf needs an id shared by the languages; one language alone can use its own names
    trees = {l: _ld(os.path.join(folder, l, 'kd.json')) for l in langs}
    for l, K in trees.items():
        K['tree'] = _skeleton(K['tree'])
        xs = [n for n, _ in L._leaves_in_order(K['tree'])]
        if len(langs) == 1:
            for n in xs: n.setdefault('id', n['n'])
        if not all(n.get('id') for n in xs): raise ValueError(f'{l}: every leaf needs an id, the same in both languages')
        dup = sorted({n['n'] for n in xs if sum(m['n'] == n['n'] for m in xs) > 1})
        if dup: raise ValueError(f'{l}: two leaves share a name; give them different names: ' + ', '.join(dup))
        json.dump(dict(tree=K['tree'], tnow=K['tnow'], **({'site': K['site']} if K.get('site') else {})), open(os.path.join(folder, l, 'kd.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    late = [r['id'] for r in recs if r['date'][:10] > trees[ref]['tnow'][:10]]
    if late: raise ValueError(f'records dated after tnow ({trees[ref]["tnow"]}): ' + ', '.join(map(str, late[:5])) + '; tnow is the date of the newest record')
    res, unknown = L.compute(folder, ref)
    if unknown: raise ValueError('not a leaf: ' + ', '.join(unknown))
    refl = [n for n, _ in L._leaves_in_order(trees[ref]['tree'])]
    ids = {}
    for n in refl:
        for k in [n['id'], n['n'], *(n.get('alias') or [])]: ids.setdefault(k, n['id'])
    score = {}
    for p in rates:
        v, _ = L.admit(p)
        if v is not None and (p.get('rubric') != 'ap' or p.get('source') == 'outside'): score[p['work']] = v
    art = {p['work'] for p in rates if p.get('rubric') == 'ap'}          # 1 to 5, shown on the works chart, never on the 1 to 4 scale
    rid = [n['id'] for n in refl]
    for l in langs:
        K = trees[l]; now = K['tnow'][:10]
        name, dom = {}, {}
        for n, d in L._leaves_in_order(K['tree']): name[n['id']] = n['n']; dom[n['n']] = d
        R, S, lab, done, ex = [], {}, {}, {}, {}
        for r in sorted(recs, key=lambda r: (r['date'], str(r['id']))):
            i, o = r['id'], r.get('outside') or {}
            by = _tr(o.get('by') or '', l)
            told = o.get('kind') in L.EXPERT          # a comment or a letter is about a work; it is not one
            text = _tr(r.get(f'excerpt_{l}') or r.get('excerpt') or '', l)
            hide = r.get('private') or not show
            title = '' if hide else (_tr(r.get(f'title_{l}') or r.get('title') or '', l) or text)[:120]
            grade = r.get('kind') == 'grade' or (o.get('kind') == 'grade' and (r.get('pct') is not None or r.get('letter')))
            x = dict(id=i, date=r['date'][:10], kind='grade' if grade else 'image' if r.get('kind') == 'image' or i in art else 'text', source=r.get('source') or '', title=title)
            if grade: x.update(course=_tr(r.get('course') or '', l) or by, item=_tr(r.get('item') or '', l) if show else '', pct=r.get('pct'), letter=r.get('letter') or '', level=r.get('level') or '', task=_tr(r.get('task') or '', l))
            R.append(x)
            S[i] = [name[ids[s]] for s in r['skills'] if s in ids and ids[s] in name]
            mine = r.get('own') in L.MINE
            made = r.get('made')
            if made is None: made = 0 if not mine or r['type'] not in L.DOING or r['register'] == 'venting' else 2 if r['type'] == 'create' and r['register'] == 'careful' else 1
            if told: made = 0
            done[i] = int(made >= 1)
            lab[i] = dict(type=None if told else TY.get(r['type'], r['type']), own=True if mine else False if r['own'] == 'ai' else None, reg=None if told else REG.get(r['register'], r['register']),
                          status=r.get('status') or ('finished' if r['register'] == 'careful' else 'exercise'), done=made, score=score.get(i))
            if not hide and text: ex[i] = text
            elif r.get('private'): ex[i] = '（不显示内容）' if l == 'zh' else '(content not shown)'
        out = {}
        for i, f in res.items():
            if not f or rid[i] not in name: continue
            w = f['why'] or {}
            last = max([r['date'] for r in f['recs']] or [f['tl'][-1][0]])
            out[name[rid[i]]] = dict(dom=dom[name[rid[i]]], g=f['now']['g'], tl=f['tl'], pend=f['now']['pending'], why=w, first=f['tl'][0][0], last=last[:7], ev=[],
                                          tired=bool(f['recs']) and f['recs'][-1].get('register') == 'venting', own=w.get('pr', 0) > 0)
        rn = [dict(p, skills=[name[ids[s]] for s in p['skills'] if s in ids and ids[s] in name]) for p in rates if p.get('rubric', 'value') == 'value']
        curves = estimate.curves(rn, dom, now)
        first = min([v['first'] for v in out.values()] + [r['date'][:7] for r in R] + [now[:7]])
        M = [m[:7] for m in estimate.months(first + '-15', now)]
        KD, CARD, EVX, MORE = shell_export.export(K['tree'], out, R, S, done, M, now, dict(cfg, rows5=estimate.rows(rates)), ex, lang=l, lab=lab, curves=curves, show_titles=show)
        if K.get('site'): KD['site'] = K['site']
        for nm, obj in dict(kd=KD, card=CARD, evx=EVX, fore=MORE['FORE'], arch=MORE['ARCH'], grades=MORE['GRADES']).items():
            json.dump(obj, open(os.path.join(folder, l, nm + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return L.apply(folder)
