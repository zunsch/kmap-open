"""Data for the other tabs of the 3D page: Who I am, Research, Grade axis, the future layer and rabbit holes.

Everything is computed from the records, the rater labels, the skill mapping and the estimated levels.
Nothing is written by hand for one person. Where the data is too short for a number, the number is left
out and the page says so, instead of guessing.
"""
import collections, datetime as dt, itertools, json, math, os, random

ORDER = 'FEDCBAS'
GV = lambda g: max(0, ORDER.index(g)) if g in ORDER else 0
TYPES = ['ask', 'arg', 'read', 'create', 'self', 'do']


def _T(lang):
    zh = lang == 'zh'
    return lambda a, b: a if zh else b


from .vote import vote
from .rate import who


def consensus(labels_dir):
    """Majority label per record across raters: type, own, reg, done (0/1/2), score."""
    L = [json.load(open(os.path.join(labels_dir, f), encoding='utf-8')) for f in sorted(os.listdir(labels_dir)) if f.endswith('.json')]
    out = {}
    ids = set().union(*[set(x) for x in L]) if L else set()
    for rid in ids:
        rs = [x[rid] for x in L if isinstance(x.get(rid), dict)]
        if not rs: continue
        mode = lambda k: vote([r.get(k) for r in rs], k, len(L))[0]
        sc = [r['score'] for r in rs if isinstance(r.get('score'), (int, float))]
        w = vote([who(r) for r in rs], 'who', len(L))[0]
        out[rid] = dict(type=mode('type'), own={'own': True, 'co': True, 'unknown': None}.get(w, False), reg=mode('reg'), status=mode('status'), done=mode('done') or 0,
                        score=sum(sc) / len(sc) if sc else None)
    return out


def _months(a, b):
    y, m = int(a[:4]), int(a[5:7]); out = []
    while (y, m) <= (int(b[:4]), int(b[5:7])):
        out.append(f'{y:04d}-{m:02d}'); m += 1
        if m > 12: y, m = y + 1, 1
    return out


def _add_months(ym, k):
    y, m = int(ym[:4]), int(ym[5:7]) + k
    while m > 12: y, m = y + 1, m - 12
    while m < 1: y, m = y - 1, m + 12
    return f'{y:04d}-{m:02d}'


def _auc(pos, neg):
    if not pos or not neg: return None
    s = 0.0
    for p in pos:
        for n in neg: s += 1 if p > n else .5 if p == n else 0
    return round(s / (len(pos) * len(neg)), 2)


def build(tree, res, records, skills_of, lab, curves, now, lang, cfg, syn, strong, show_titles=False):
    t = _T(lang)
    now = now[:10]; now7 = now[:7]
    rec = {r['id']: r for r in records}
    texts = [r for r in records if r.get('kind') != 'grade']
    leaf_dom, leaf_par, branches, doms = {}, {}, collections.OrderedDict(), []
    def walk(n, dom=None, par=None):
        d = n.get('dom') or dom
        if n.get('dom') and n.get('t') != 'leaf' and n['dom'] not in doms: doms.append(n['dom'])
        if n.get('t') == 'leaf':
            leaf_dom[n['n']] = d; leaf_par[n['n']] = par
            branches.setdefault(par, []).append(n['n'])
        for c in n.get('k', []) or []: walk(c, d, n['n'])
    walk(tree)
    g = lambda s: res[s]['g'] if s in res else 'F'
    pend = lambda s: bool(res.get(s, {}).get('pend'))
    ab = lambda s: 'E' if (res.get(s, {}).get('why') or {}).get('basis') == 'ai' else min(g(s), 'D', key=GV) if pend(s) else g(s)      # unmeasured letters rank as "did it"
    gt = lambda s: g(s) + (t('，未测', ', not measured') if pend(s) else '')
    TYPE_ROLE = {'ask': t('提问者', 'Questioner'), 'arg': t('论证者', 'Arguer'), 'read': t('读者', 'Reader'),
                 'create': t('创作者', 'Maker'), 'self': t('反思者', 'Reflector'), 'do': t('实干者', 'Doer')}
    TYPE_ACT = {'ask': t('提问', 'asking'), 'arg': t('论证', 'arguing'), 'read': t('读别人的东西', 'reading others'),
                'create': t('创作', 'making'), 'self': t('反思自己', 'reflecting'), 'do': t('动手做事', 'doing by hand')}
    TYPE_SK = {'ask': t('问题建构', 'framing questions'), 'arg': t('论证与批判', 'argument and critique'), 'read': t('阅读与解读', 'reading and interpretation'),
               'create': t('创作与表达', 'creating and expressing'), 'self': t('反思与元认知', 'reflection and metacognition'), 'do': t('动手实践', 'hands-on practice')}

    # per-record facts
    F = []
    for r in texts:
        L = lab.get(r['id']) or {}
        sk = skills_of.get(r['id'], [])
        if r.get('kind') == 'image':       # a photo of the person's work: made, whatever stage it is at
            st = r.get('status') or vote([L.get('status')], 'status')[0]
            L = dict(L, type='create', own=True, reg=None, done=2 if st == 'finished' else 1, score=None)
        F.append(dict(id=r['id'], d=r['date'][:10], m=r['date'][:7], y=r['date'][:4], type=L.get('type'), own=L.get('own'),
                      reg=L.get('reg'), done=L.get('done') or 0, score=L.get('score'), sk=sk,
                      doms=sorted({leaf_dom[s] for s in sk if s in leaf_dom}), title=(r.get('title') or '').strip()))
    F.sort(key=lambda x: x['d'])
    first7 = F[0]['m'] if F else now7
    allm = _months(first7, now7)

    # ---------------- attributes: one per field that has skills ----------------
    attr = [d for d in doms if any(leaf_dom.get(s) == d for s in res)] or doms[:6]
    if len(attr) < 3: attr = (attr + [d for d in doms if d not in attr])[:3]

    # ---------------- Who I am: pairs (field crossings) ----------------
    pairs = []
    for x in syn:
        works = []
        for f in F:
            if f['done'] >= 1 and f['own'] is not False and x['doms'][0] in f['doms'] and x['doms'][1] in f['doms']: works.append([f['d'], False])
        pairs.append(dict(doms=x['doms'], works=works, top=x['p'][:8], qtop=x['p'][:6], cls=x['n']))

    habits = collections.defaultdict(collections.Counter)
    for f in F:
        if f['type'] in TYPE_ROLE and f['reg'] != 'venting': habits[f['y']][TYPE_ROLE[f['type']]] += 1
    habits = {y: c.most_common(8) for y, c in sorted(habits.items())}
    hm = collections.defaultdict(collections.Counter)          # by month, so a view of March never sees June
    for f in F:
        if f['type'] in TYPE_ROLE and f['reg'] != 'venting': hm[f['m']][TYPE_ROLE[f['type']]] += 1
    hm = {m: sorted(c.items()) for m, c in sorted(hm.items())}

    # thinking levels: VALUE scores of careful, own writing mapped to the habits-of-mind skills
    # by the domain's name, not its position in the tree (cfg "think_domain" overrides)
    tdom = (cfg or {}).get('think_domain') or next((d for d in doms if d in ('Habits of mind', 'Thinking', '思维', '思维习惯')), None)       # no such field: the panel stays empty
    hom = [s for s, d in leaf_dom.items() if d == tdom]
    cnt = collections.Counter(s for f in F for s in f['sk'] if s in hom and f['reg'] == 'deliberate' and f['own'] and f['score'])
    think = {}
    for i, (s, _) in enumerate(sorted(cnt.items(), key=lambda kv: (-kv[1], hom.index(kv[0])))[:5]):
        y = collections.defaultdict(list); mo = collections.defaultdict(list)
        for f in F:
            if s in f['sk'] and f['reg'] == 'deliberate' and f['own'] and f['score']:
                y[f['y']].append(f['score']); mo[f['m']].append(f['score'])
        # m: by month, so a view of any month uses only that month and earlier (no later scores leak back)
        think[f'k{i}'] = dict(n=s, max=4, y={yy: [round(sum(v) / len(v), 2), len(v)] for yy, v in y.items()},
                              m={mm: [round(sum(v) / len(v), 3), len(v)] for mm, v in sorted(mo.items())})

    ex = []
    for m in allm:
        fs = [f for f in F if f['m'] == m]
        if not fs: continue
        ex.append([m, len(fs), sum(1 for f in fs if f['done'] >= 2), 0, sum(1 for f in fs if f['own'] is False), sum(1 for f in fs if f['own'])])

    # ---------------- spectra: where you sit between two ends, by half-year ----------------
    def halves():
        out = []; m = first7
        m = m[:5] + ('01' if int(m[5:7]) <= 6 else '07')
        while m <= now7:
            out.append((m, _add_months(m, 5))); m = _add_months(m, 6)
        return out
    def spec(axis, l, r, val, why, ptw):
        pts = [[f['d'], ptw(f), 'own' if f['own'] else ('ai' if f['own'] is False else 'q')] for f in F]
        phases = []
        for a, b in halves():
            fs = [f for f in F if a <= f['m'] <= b]
            v = val(fs)
            if v is None or len(fs) < 5: continue
            side = r if v >= .6 else l if v <= .4 else t('两边都有', 'both')
            phases.append([a, min(b, now7), f"{side}（{round(v * 100)}%）" if lang == 'zh' else f"{side} ({round(v * 100)}%)", round(v, 3)])
        txt = (t('各段：', 'By half-year: ') + t('；', '; ').join(f"{p[0]} {p[2]}" for p in phases)) if phases else t('记录还太少，分不出段。', 'Too few records to split into periods.')
        return dict(axis=axis, l=l, r=r, v=phases[-1][3] if phases else .5, pro=t('按记录计算', 'computed from records'),
                    verdict=t('待定：没有专业常模可比', 'pending: no published norm to compare'), why=why,
                    yours='', ev=[], tl=dict(pts=pts, phases=phases, status='', txt=txt, nrec=len(pts), last=F[-1]['d'] if F else ''))
    share = lambda fs, pred, base=lambda f: True: (lambda b: sum(1 for f in b if pred(f)) / len(b) if b else None)([f for f in fs if base(f)])
    def hhi(fs):
        c = collections.Counter(d for f in fs for d in f['doms'])
        n = sum(c.values())
        return None if not n else 1 - sum((v / n) ** 2 for v in c.values())
    spectra = [
        spec(t('想和做', 'Thinking and doing'), t('只是想、问', 'only thinking, asking'), t('做出来', 'making it'),
             lambda fs: share(fs, lambda f: f['done'] >= 1),
             t('每条记录都标了"有没有真的做出或正在亲手做"，这里是做了的比例。', 'Each record is labelled: did you actually make or do something. This is the share that did.'),
             lambda f: 1 if f['done'] >= 1 else .4),
        spec(t('自己写和交给 AI', 'Own work and AI'), t('交给 AI', 'handed to AI'), t('自己写', 'your own'),
             lambda fs: share(fs, lambda f: f['own'] is True, lambda f: f['own'] is not None),
             t('每条记录都标了是不是你自己写的、自己想的；这里是自己的比例。', 'Each record is labelled: is it your own writing and thinking; this is the own share.'),
             lambda f: 1 if f['own'] else .4),
        spec(t('随口和认真', 'Casual and careful'), t('随口一句', 'casual'), t('认真写的', 'careful writing'),
             lambda fs: share(fs, lambda f: f['reg'] == 'deliberate', lambda f: f['reg'] is not None),
             t('"认真写的"是标为有意写作的记录，只有这些进质量分。', '"Careful" means the record was labelled deliberate writing; only these count toward quality.'),
             lambda f: 1 if f['reg'] == 'deliberate' else .4),
        spec(t('读别人和自己产出', 'Taking in and putting out'), t('读别人的', 'reading others'), t('自己产出', 'your own output'),
             lambda fs: share(fs, lambda f: f['type'] in ('create', 'arg', 'do'), lambda f: f['type'] in ('read', 'create', 'arg', 'do')),
             t('在读、论证、创作、实务四类记录里，后三类（自己产出）的比例。', 'Among reading, argument, making and practice records, the share of the last three (your own output).'),
             lambda f: 1 if f['type'] in ('create', 'arg', 'do') else .4),
        spec(t('集中和分散', 'Focused and spread'), t('集中在少数领域', 'a few fields'), t('分散在很多领域', 'many fields'),
             hhi, t('按每段时间里记录涉及的领域算分散程度（1 减去 Herfindahl 指数）。', 'Spread across fields in each period (1 minus the Herfindahl index).'),
             lambda f: .7),
    ]

    # ---------------- core: your strongest line ----------------
    top_sk = strong[:4]
    core_items = []
    for s in top_sk:
        fs = [f for f in F if s in f['sk'] and f['done'] >= 1] or [f for f in F if s in f['sk']]
        for f in fs[-2:]:
            label = (f['title'] if show_titles and f['title'] else TYPE_ACT.get(f['type'], ''))
            core_items.append((f['m'], f"{f['m']} · {s}（{gt(s)}）：{label}" if lang == 'zh' else f"{f['m']} · {s} ({gt(s)}): {label}"))
    core_items.sort()
    core = dict(claim=(t('按证据，你最强的是 ', 'By the evidence, your strongest skills are ') + t('、', ', ').join(f"{s}（{gt(s)}）" if lang == 'zh' else f"{s} ({gt(s)})" for s in top_sk) + t('。', '.'))
                if top_sk else t('还没有点亮的技能。', 'No skills are lit yet.'),
                data=[x[1] for x in core_items][:6],
                warrant=t('取当前等级最高的几项技能，列出它们最近做过的证据。先排测出来的，再排只做过、还没测的。', 'The highest-level skills right now, with their latest evidence of doing. Measured skills come first, then skills that were done but not measured.'))
    core_dates = [x[0] for x in core_items][:6]

    # ---------------- want: what you keep coming back to but have not made ----------------
    asked = collections.Counter(); made = collections.Counter(); firstm = {}
    for f in F:
        for s in f['sk']:
            asked[s] += 1; made[s] += 1 if f['done'] >= 1 else 0
            firstm.setdefault(s, f['m'])
    wants = [s for s, n in asked.most_common() if n >= 3 and made[s] == 0][:6]
    want = dict(claim=(t('你反复回到、但还没有做出东西的：', 'You keep coming back to these but have not made anything in them yet: ') + t('、', ', ').join(wants) + t('。', '.')) if wants else '',
                data=[[s, t(f'{asked[s]} 条记录，做出或正在做的 {made[s]} 条，最早 {firstm[s]}', f'{asked[s]} records, {made[s]} made or in progress, first {firstm[s]}')] for s in wants],
                warrant=t('一项技能出现在至少 3 条记录里、一件都没有做出来，就算"想要但没做"。', 'A skill in at least 3 records with nothing made counts as "wanted, not made".'),
                limit=t('这只说明你常想到它，不说明你该去做它。', 'This only shows you often think about it, not that you should do it.'))
    want_dates = [firstm[s] for s in wants]

    # ---------------- paths: strengths -> next -> directions ----------------
    co = collections.Counter()
    for f in F:
        for a, b in itertools.combinations(sorted(set(f['sk'])), 2): co[(a, b)] += 1
    cof = lambda a, b: co[tuple(sorted((a, b)))]
    p_from = [[s, GV(ab(s))] for s in strong[:5]]
    nxt = [s for s in sorted(asked, key=lambda s: -sum(cof(s, x[0]) for x in p_from)) if GV(g(s)) <= 2 and s not in dict(p_from)][:5]
    p_mid = [[s, max(1, GV(g(s)))] for s in nxt]
    dirs = [d['n'] for d in (cfg.get('directions') or [])][:5] or [x['n'] for x in syn[:5]]
    p_to = [[d, 3] for d in dirs]
    links = []
    for i, (a, _) in enumerate(p_from):
        for j, (b, _) in enumerate(p_mid):
            c = cof(a, b)
            if c: links.append([i, j, round(min(1, c / 4), 2)])
    for j, (b, _) in enumerate(p_mid):
        for k, d in enumerate(dirs):
            sx = next((x for x in syn if x['n'] == d), None)
            if sx and leaf_dom.get(b) in sx['doms']: links.append([f'm{j}', k, .6])
    paths = {'from': p_from, 'mid': p_mid, 'to': p_to, 'links': links,
             'note': t('左边是现在最强的技能，中间是和它们一起出现过、但还低的技能，右边是你的领域交叉。线越粗，一起出现得越多。', 'Left: your strongest skills now. Middle: skills that appeared with them but are still low. Right: your field crossings. Thicker lines appeared together more.')}

    # 3D identity nodes on my tree: [name, text, linked skills, first month]
    lit_n = [s for s in res if res[s]['g'] != 'F']
    xp = sum(GV(res[s]['g']) for s in lit_n)
    litg = sorted((ab(s) for s in lit_n), key=GV)
    med = litg[(len(litg) - 1) // 2] if litg else 'F'
    RNM = {'F': t('未入门', 'Not started'), 'E': t('新手', 'Novice'), 'D': t('学徒', 'Apprentice'), 'C': t('熟手', 'Journeyman'), 'B': t('精英', 'Advanced'), 'A': t('大师', 'Master')}
    level = dict(xp=xp, lv=xp // 10, rank=med, rankName=RNM[med], lit=len(lit_n), tot=len(leaf_dom),
                 rule=t('每项技能按等级计分：E 1、D 2、C 3、B 4、A 5；总分是经验，每 10 点升一级。阶位取点亮技能的中位数，没测过的最多按 D 算。',
                        'Each skill scores by level: E 1, D 2, C 3, B 4, A 5. The total is XP; every 10 points is a level. Rank is the median of lit skills; one that was never measured counts as D at most.'))
    main = syn[0] if syn else None
    klass = dict(main=main['n'] if main else t('未定', 'undecided'),
                 mainWhy=(t(f'当前最强的领域交叉：{main["n"]}（{main["g"]}，{main["works"]} 件作品）。', f'Your strongest field crossing now: {main["n"]} ({main["g"]}, {main["works"]} works).') if main
                          else t('还没有同时用到两个领域的作品。', 'No work uses two fields yet.')))
    sp_txt = t('；', '; ').join(f"{x['axis']}：{x['tl']['phases'][-1][2]}" if lang == 'zh' else f"{x['axis']}: {x['tl']['phases'][-1][2]}" for x in spectra if x['tl']['phases'])
    idn = [[t('最强主线', 'Strongest line'), core['claim'], top_sk, core_dates[0] if core_dates else ''],
           [t('你真正想要的', 'What you really want'), want['claim'] or t('还推不出来。', 'Not enough evidence yet.'), wants, want_dates[0] if want_dates else ''],
           [t('职业：', 'Class: ') + klass['main'], klass['mainWhy'], (main['p'][:5] if main else []), main['first'][:7] if main else ''],
           [f"Lv {level['lv']} · {level['rankName']}", level['rule'], ['RR'], ''],
           [t('思想坐标', 'Coordinates'), sp_txt or t('记录还太少。', 'Too few records.'), [s for s in hom if s in res][:5], first7]]
    # growth path: one step per half-year, from the data
    grow = []
    for a, b in halves():
        fs = [f for f in F if a <= f['m'] <= b]
        if len(fs) < 3: continue
        c = collections.Counter(s for f in fs for s in f['sk'])
        dc = collections.Counter(d for f in fs for d in f['doms'])
        nd = sum(1 for f in fs if f['done'] >= 2)
        grow.append(dict(a=max(a, first7), b=min(b, now7), n=(dc.most_common(1)[0][0] if dc else t('记录', 'records')),
                         me=t('最多的技能：', 'Most-used skills: ') + t('、', ', ').join(s for s, _ in c.most_common(4)) + t('。', '.'),
                         who=t(f'{len(fs)} 条记录，做完的 {nd} 件；最常做的事：{TYPE_ACT.get(collections.Counter(f["type"] for f in fs).most_common(1)[0][0], "")}。',
                               f'{len(fs)} records, {nd} finished; most common: {TYPE_ACT.get(collections.Counter(f["type"] for f in fs).most_common(1)[0][0], "")}.'), gap=1))
    val = [dict(d=f['m'], s=round(f['score'], 2), n=(f['title'] if show_titles and f['title'] else f['d']), b=1)
           for f in F if f['reg'] == 'deliberate' and f['own'] and f['score'] and f['type'] in ('arg', 'create', 'read')]
    ID = dict(idn=idn, level=level, **{'class': klass}), dict(spectra=spectra, spectraNote=t('每一条都按你的记录算：0 在左端，1 在右端。按半年分段，最后一段是现在的位置。', 'Each one is computed from your records: 0 is the left end, 1 the right. Split by half-year; the last period is where you are now.'),
              tlNote=t('下面的点是每条记录：实心是你自己写的，空心是 AI 成文的，灰点是只有提问。', 'Dots are records: solid is your own writing, hollow is written by AI, grey is a question only.'),
              core=core, coreDates=core_dates, want=want, wantDates=want_dates, paths=paths,
              heads=[t('现在的强项', 'Strengths now'), t('下一步可以长的', 'Could grow next'), t('领域交叉', 'Field crossings')])
    ID = dict(ID[0], **ID[1])
    IDT = dict(pairs=pairs, habits=habits, hm=hm, think=think, ex=ex)

    # ---------------- hidden interests (branch level) ----------------
    latent, cut = [], _add_months(now7, -6)
    for br, leaves in branches.items():
        fs = [f for f in F if any(s in leaves for s in f['sk'])]
        if len(fs) < 3: continue
        best = max((g(s) for s in leaves), key=GV)
        if GV(best) > 1: continue
        ms = sorted({f['m'] for f in fs})
        span = (dt.date.fromisoformat(fs[-1]['d']) - dt.date.fromisoformat(fs[0]['d'])).days
        ctx = collections.Counter(TYPE_ACT.get(f['type'], '?') for f in fs)
        phase = (t('正在形成的个人兴趣', 'emerging individual interest') if len(ms) >= 3 and span >= 180 and len(ctx) >= 2
                 else t('维持的情境兴趣', 'maintained situational interest') if len(ms) >= 2 else t('被引发的情境兴趣', 'triggered situational interest'))
        near = [s for s, _ in collections.Counter(s for f in fs for s in f['sk'] if s not in leaves and GV(g(s)) >= 2).most_common(2)]
        sib = [s for s in leaves if GV(g(s)) >= 2]
        pre = ([t('可以', 'yes'), t(f'同一分支里你已经有 {sib[0]}（{g(sib[0])}）。', f'You already have {sib[0]} ({g(sib[0])}) in this branch.')] if sib
               else [t('先补基础', 'build basics first'), t('这个分支里你还没有做过的技能，先从最基础的一项开始。', 'Nothing in this branch has been done yet; start with its most basic skill.')])
        used = [s for s in leaves if any(s in f['sk'] for f in fs)]
        latent.append(dict(n=br, score=round(len(fs) * len(ms) / 10, 2), rows=len(fs), months=len(ms), first=fs[0]['m'], last=fs[-1]['m'],
                           span=span, nctx=len(ctx), ctx=dict(ctx), phase=phase, best=best, near=near, pre=pre, leaves=used,
                           want=[[s, g(s), asked[s]] for s in used]))
    latent.sort(key=lambda x: -x['score'])
    latent = latent[:6]
    # back-test: rank branches by records before the cut, see which keep appearing after it
    before = collections.Counter(); after = set()
    for f in F:
        for s in f['sk']:
            br = leaf_par.get(s)
            if f['m'] < cut: before[br] += 1
            else: after.add(br)
    backtest = dict(top=[], hit_top=0, hit_rest=0, n_rest=0, cut=cut)
    if before and F and F[0]['m'] < _add_months(cut, -6):
        k = max(3, len(latent))
        top = [b for b, _ in before.most_common(k)]; rest = [b for b in before if b not in top]
        backtest = dict(top=top, hit_top=sum(1 for b in top if b in after), hit_rest=sum(1 for b in rest if b in after), n_rest=len(rest), cut=cut)

    # ---------------- forecast: will a skill come back / appear for the first time in 12 months ----------------
    act = collections.defaultdict(set)
    for f in F:
        for s in f['sk']: act[s].add(f['m'])
    leaves_all = list(leaf_dom)
    def feats(s, c):
        ms = [m for m in act[s] if m < c]
        if ms:
            rec12 = sum(1 for m in ms if m >= _add_months(c, -12))
            since = len(_months(max(ms), c)) - 1
            return 're', rec12 + 3 / (1 + since)
        dm = leaf_dom.get(s); br = leaf_par.get(s)
        dact = sum(1 for x in leaves_all if leaf_dom.get(x) == dm for m in act[x] if _add_months(c, -12) <= m < c)
        sibs = sum(1 for x in branches.get(br, []) if any(m < c for m in act[x]))
        return 'new', dact / 10 + sibs
    cuts = [m for m in allm if m >= _add_months(first7, 6) and _add_months(m, 12) <= now7]
    train = {'re': [], 'new': []}; dated = {'re': [], 'new': []}
    for c in cuts:
        for s in leaves_all:
            k, sc = feats(s, c)
            y = any(c <= m < _add_months(c, 12) for m in act[s])
            train[k].append((sc, y)); dated[k].append((c, sc, y, s))
    def calib(rows):
        if len(rows) < 30 or len({y for _, y in rows}) < 2: return None
        # five bins by score, but equal scores always stay in one bin (a tie cannot be split into 0% and 100%)
        rows = sorted(rows, key=lambda r: r[0]); n = len(rows); bins = []; i = 0
        while i < n:
            j = max(i + 1, min(n, i + -(-n // 5)))
            while j < n and rows[j][0] == rows[j - 1][0]: j += 1
            part = rows[i:j]; bins.append((part[-1][0], sum(y for _, y in part) / len(part))); i = j
        return bins
    def holdout(rows):
        """Train on early cut months, test on later ones whose outcome windows start after every training window has
        ended. Returns (test size, Brier score, Brier score of always saying the base rate) or None."""
        cs = sorted({r[0] for r in rows})
        for test0 in cs[::-1]:
            tr = [(x, y) for c, x, y, _ in rows if _add_months(c, 12) <= test0]; te = [r[1:] for r in rows if r[0] >= test0]
            m = calib(tr)
            if not m or len(te) < 30 or len({y for _, y, _ in te}) < 2: continue
            base = sum(y for _, y in tr) / len(tr)
            pr = lambda x: next((r for th, r in m if x <= th), m[-1][1])
            by = collections.OrderedDict()          # the same skill in several months is one witness, not several
            for x, y, s in te: by.setdefault(s, []).append((base - y) ** 2 - (pr(x) - y) ** 2)
            gain = list(by.values()); rnd = random.Random(0); boot = []
            for _ in range(400):
                g_ = [d for v in rnd.choices(gain, k=len(gain)) for d in v]; boot.append(sum(g_) / len(g_))
            b1 = sum((pr(x) - y) ** 2 for x, y, _ in te) / len(te); b0 = sum((base - y) ** 2 for _, y, _ in te) / len(te)
            # clearly better: 5% lower error or more, and still better in 97.5% of resamples
            return len(te), round(b1, 4), round(b0, 4), b1 <= .95 * b0 and sorted(boot)[10] > 0
        return None
    hold = {k: holdout(v) for k, v in dated.items()}
    # a probability is shown only if it beat the base rate on months it had not seen
    good = {k: bool(h) and h[3] for k, h in hold.items()}
    cal = {k: calib(v) if good[k] else None for k, v in train.items()}
    evm = {}
    for k, key in (('re', 'reengage'), ('new', 'newstart')):
        rows = train[k]
        pos = [s for s, y in rows if y]; neg = [s for s, y in rows if not y]
        h = hold[k] or (0, None, None, False)
        evm[key] = dict(n=len(rows), base=round(len(pos) / len(rows), 3) if rows else 0, auc=_auc(pos[:3000], neg[:3000]) if rows else None,
                        test=h[0], brier=h[1], brier_base=h[2], ok=good[k])
    items = []
    KN = {'re': '复发', 'new': '开新'}       # internal keys the page uses
    if cal['re'] or cal['new']:
        for s in leaves_all:
            k, sc = feats(s, _add_months(now7, 1))
            if not cal[k]: continue
            p = next((r for th, r in cal[k] if sc <= th), cal[k][-1][1])
            z = t('很可能', 'likely') if p >= .6 else t('有可能', 'possible') if p >= .3 else t('可能性低', 'unlikely')
            last_ev = [[f['d'], (f['title'] if show_titles and f['title'] else TYPE_ACT.get(f['type'], ''))] for f in F if s in f['sk']][-2:]
            why = (t(f'过去 12 个月里有 {len([m for m in act[s] if m >= _add_months(now7, -11)])} 个月碰过它，最近一次 {max(act[s])}。', f'Touched in {len([m for m in act[s] if m >= _add_months(now7, -11)])} of the last 12 months, last in {max(act[s])}.')
                   if k == 're' else t('同一领域最近的活跃度，加上同一分支里你已经碰过几项。', 'How active the same field has been lately, plus how many skills in the same branch you have touched.'))
            items.append(dict(id=s, k=KN[k], p=round(p, 3), r=round(sc, 3), z=z, why=why, pre=None, ev=last_ev,
                              st=(t('活跃', 'active') if k == 're' and max(act[s]) >= _add_months(now7, -2) else ''), m=len(act[s]), br=leaf_par.get(s) or '', last=max(act[s]) if act[s] else ''))
    re_items = sorted([x for x in items if x['k'] == '复发'], key=lambda x: -x['p'])
    combos = []
    for a, b in itertools.combinations(re_items[:12], 2):
        c = cof(a['id'], b['id'])
        if c >= 2: combos.append(dict(a=a['id'], b=b['id'], p=round(a['p'] * b['p'], 3), co=c, why=''))
    combos = sorted(combos, key=lambda x: -x['p'])[:5]
    far = []
    for d in (cfg.get('directions') or []):
        far.append(dict(id=d['n'], keys=[k for k, _ in d.get('keys', [])][:5], fit=d.get('fit'), note=d.get('note', ''), kind=t('方向', 'direction')))
    if not far:
        for x in syn[:5]:
            far.append(dict(id=x['n'], keys=x['p'][:5], fit=None, note=t(f'{x["works"]} 件作品同时用到两边。', f'{x["works"]} works use both.'), kind=t('方向', 'direction')))
    path = dict(nodes=[combos[0]['a'], combos[0]['b']] if combos else [], dir='')
    if combos and far:
        best = max(far, key=lambda f: len(set(f['keys']) & set(path['nodes'])))
        path['dir'] = best['id']
    fam = {}
    for br, leaves in branches.items():
        ms = set().union(*[act[s] for s in leaves]) if leaves else set()
        if len(ms) < 3: continue
        mm = max((len(act[s]) for s in leaves), default=0)
        fam[br] = dict(m=len(ms), mm=mm, mem=[s for s in leaves if act[s]][:10], st=t('分散', 'spread') if mm <= 4 else t('集中', 'focused'))
    sc_hidden = [b for b, x in fam.items() if x['m'] >= 6 and x['mm'] <= 4]
    FORE = dict(items=items, combos=combos, far=far, path=path, ev=evm, sc=sc_hidden, fam=fam, now=now, ok=bool(items))

    # ---------------- career chain: the six kinds of records ----------------
    K = TYPES
    series = []
    for m in allm:
        fs = [f for f in F if f['m'] <= m]
        f6 = [f for f in fs if f['m'] > _add_months(m, -6)]
        f12 = [f for f in fs if f['m'] > _add_months(m, -12)]
        cb = {k: len({d for f in fs if f['type'] == k for d in f['doms']}) for k in K}
        tb = {k: len({d for f in f6 if f['type'] == k for d in f['doms']}) for k in K}
        core_k = max(K, key=lambda k: (cb[k], sum(1 for f in fs if f['type'] == k)))
        cur_k = max(K, key=lambda k: (tb[k], sum(1 for f in f6 if f['type'] == k)))
        rd = sum(1 for f in f12 if f['type'] == 'read') / len(f12) if f12 else 0
        own_known = [f for f in f12 if f['own'] is not None and f['reg'] == 'deliberate' and f['type'] in ('arg', 'create', 'read', 'self')]
        aiw = (sum(1 for f in own_known if f['own'] is False) / len(own_known)) if len(own_known) >= 10 else None
        series.append(dict(m=m, n=len(fs), n6=len(f6), core=core_k, cur=cur_k, sub='', cb=cb, tb=tb, cite=round(rd, 3),
                           ai=aiw, n12=len(f12), aiw=aiw, nw=len(own_known)))
    bt = []
    for i, s in enumerate(series):
        if i >= 12 and i + 6 < len(series):
            pred = s['cur']; after = series[i + 6]['tb']
            rank = sorted(K, key=lambda k: -after[k]).index(pred) + 1
            bt.append(dict(cut=s['m'] + '-01', pred=pred, before=s['tb'], after=after, actual_rank=rank, after_top=max(K, key=lambda k: after[k])))
    tab = {}
    for a, b in halves():
        fs = [f for f in F if a <= f['m'] <= b]
        key = a[:4] + ('H1' if a[5:7] == '01' else 'H2')
        tab[key] = dict(N=len(fs), **{k: dict(n=sum(1 for f in fs if f['type'] == k), share=0, fams=[]) for k in K})
    CL = {k: [TYPE_ROLE[k], TYPE_SK[k], TYPE_ACT[k]] for k in K}
    # next steps, from the data
    # skills worth raising: practised by the person in the last year, below B, and not just been given up in anger
    raise_ = [s for s in strong if GV(ab(s)) < GV('B') and res[s].get('own') and not res[s].get('tired') and res[s]['last'] >= _add_months(now7, -12)]
    nexts = []
    last = series[-1] if series else None
    if last and last['n12'] >= 20 and last['cite'] < .15:
        nexts.append(dict(w=t('接下来', 'next'), t=t('读一本和你最强领域相关的书，读完自己写一页回应', 'Read one book in your strongest field and write a one-page response yourself'),
                          d=t('最近 12 个月里读别人东西的记录不到 15%。', 'Under 15% of the last 12 months of records are reading.'), m=t('负面状态"读得少"', 'the "reads little" state'), k='rd'))
    if last and last['aiw'] is not None and last['aiw'] >= .2:
        nexts.append(dict(w=t('接下来', 'next'), t=t('下一篇认真写的东西不让 AI 起草', 'Write your next careful piece without an AI draft'),
                          d=t(f'最近 12 个月认真写的记录里有 {round(last["aiw"] * 100)}% 是 AI 成文。', f'{round(last["aiw"] * 100)}% of careful writing in the last 12 months was written by AI.'), m=t('负面状态"靠 AI 展开"', 'the "leans on AI" state'), k='ai'))
    for s in raise_[:2]:
        ms = {x[0]: x for x in ((res[s].get('why') or {}).get('miss') or [])}
        if 'split' in ms: w_, d_ = t(f'把 {s} 里评分有分歧的作品再找一个人评', f'Get one more judgement of the disputed work in {s}'), t('评的人意见不一致，先弄清再练。', 'The raters disagree; settle that before practising more.')
        elif 'scale' in ms: w_, d_ = t(f'{s}：测一次', f'{s}: take one test'), t('这项有自己的标准（考级、等级考试、成绩），测了才知道水平。', 'This skill has its own scale (an exam, a grade, a time or distance); one result says more than another month of notes.')
        elif 'judge' in ms: w_, d_ = t(f'把 {s} 的作品给一位内行看，请他写几句', f'Show your {s} to someone qualified and ask for a few written lines'), t('画和实物不让 AI 打分，只认老师、评审和考试。', 'AI does not rate visual work; only teachers, juries and exams count.')
        elif 'works' in ms: w_, d_ = t(f'把 {s} 的 {ms["works"][1]} 件做完的作品拿去评', f'Have {ms["works"][1]} finished pieces of {s} rated'), t('现在只知道做过，还不知道做得多好。', 'It is known that you do it, not yet how well.')
        elif 'score' in ms: w_, d_ = t(f'{s}：对照量表，在下一件里只改最弱的一处', f'{s}: compare with the rubric and change only the weakest point in the next piece'), t(f'近期作品的稳妥估计是 {ms["score"][3]}，到 {ms["score"][1]} 要 {ms["score"][2]}。', f'Your recent works hold {ms["score"][3]}; {ms["score"][1]} starts at {ms["score"][2]}.')
        else: continue
        nexts.append(dict(w=t('这一季', 'this season'), t=w_, d=d_, m=t(f'{s} 的等级', f'the level of {s}'), k='up' + str(len(nexts))))
    if wants:
        nexts.append(dict(w=t('这一季', 'this season'), t=t(f'在 {wants[0]} 上做出一件完成的东西', f'Finish one thing in {wants[0]}'),
                          d=t('它出现得很多，但还没有做出来的记录。', 'It comes up often, but nothing has been made yet.'), m=t('"想要但没做"这一项', 'the "wanted, not made" list'), k='mk'))
    ARCH = dict(series=series, K=K, CL=CL, backtest=bt, tab=tab, next=nexts[:6])

    # ---------------- grade axis ----------------
    GS = []
    scale = grade_scale(cfg, lang)
    for r in records:
        if r.get('kind') != 'grade': continue
        pct, letter = r.get('pct'), r.get('letter') or ''
        if pct is None and letter:
            pct = next((s[1] + 5 for s in scale if s[0] == letter), None)
        if pct is None: continue
        GS.append(dict(src=t('学校成绩', 'School grades'), sub=r.get('course', ''), course=r.get('item') or r.get('course', ''), d=r['date'][:10],
                       v=round(pct, 1), raw=(f"{round(r['pct'], 1)}%" if r.get('pct') is not None else '') + (f" ({letter})" if letter else ''),
                       letter=letter, prof=False, gr=r.get('level') or '', task=r.get('task') or ''))
    GL = {'analysis': t('分析', 'analysis'), 'creation': t('创作', 'creation'), 'reflection': t('反思', 'reflection'),
          'practice': t('实务', 'practice'), 'inquiry': t('探究', 'inquiry'), 'work': t('作品', 'works')}
    GA = []
    for key, pts in curves.items():
        if '·' not in key: continue
        dm, gr = key.split('·', 1)
        sub = f"{dm} · {GL.get(gr, gr)}"
        for m, v, n, *e in pts:
            GA.append(dict(src=t('能力估计', 'Ability estimate'), sub=sub, course='', d=m + '-15', v=v, n=n, **(dict(se=e[0]) if e else {})))
    art = []
    for r in records:
        if r.get('kind') == 'image' and (r.get('status') or (lab.get(r['id']) or {}).get('status')) == 'finished':
            sc = (lab.get(r['id']) or {}).get('score')
            if sc: art.append(dict(id=r['id'], n=(r.get('title') if show_titles else '') or r['date'][:7], d=r['date'][:10], v=round(sc, 2)))
    curve = []
    for m in allm:
        ps = [a for a in art if a['d'][:7] <= m]
        if ps:
            w = [(.5 ** (len(_months(a['d'][:7], m)) / 12), a['v']) for a in ps]
            curve.append([m, round(sum(a * b for a, b in w) / sum(a for a, _ in w), 2), str(len(ps))])
    GART = dict(pts=art, ex=[], curve=curve, off=[])
    GRADES = dict(school=GS, ability=dict(curves=GA, pts=[], rows=cfg.get('rows5') or []), art=GART, scale=scale,
                  t0=min([x['d'] for x in GS] + [x['d'] for x in GA] + [first7 + '-01'])[:7], t1=now7)

    # ---------------- rabbit holes: skills with a string of projects ----------------
    pj = {}
    for s in leaves_all:
        fs = [f for f in F if s in f['sk'] and (f['done'] >= 1 or f['type'] in ('create', 'do'))]
        if len(fs) >= 3 and len({f['m'] for f in fs}) >= 2:
            pj[s] = [[(f['title'] if show_titles and f['title'] else f['d']), 1 if f['done'] >= 1 else 0, f['d']] for f in fs][-24:]
    fore_by = {x['id']: x for x in items}
    plan = default_plan(raise_, wants, {s for s in raise_ if any(m[0] == 'scale' for m in (res[s].get('why') or {}).get('miss') or [])}, g, now, lang, cfg)
    return dict(attrDoms=attr, id=ID, idt=IDT, latent=latent, backtest=backtest, plan=plan, grow=grow, val=val, norms=[2.0, 2.35]), FORE, ARCH, GRADES, pj, fore_by


BC_SCALE = [['A', 86, 4, '优秀（86–100%）', 'Excellent (86–100%)'], ['B', 73, 3, '很好（73–85%）', 'Very good (73–85%)'],
            ['C+', 67, 2.5, '好（67–72%）', 'Good (67–72%)'], ['C', 60, 2, '合格（60–66%）', 'Satisfactory (60–66%)'],
            ['C-', 50, 1, '勉强（50–59%）', 'Minimal pass (50–59%)'], ['I', 0, 0, '未完成', 'Incomplete']]


def grade_scale(cfg, lang):
    """Letter-grade scale: [letter, lowest %, grade points, description]. Default is the British Columbia (Canada) provincial scale;
    set "grade_scale" in the config to use your own, e.g. [["A", 90, 4, "90–100%"], ["B", 80, 3, "80–89%"], ...], highest first."""
    sc = cfg.get('grade_scale')
    if sc: return [list(x[:3]) + [x[3] if len(x) > 3 else x[0]] for x in sc]
    return [[a, b, c, (en if lang == 'en' else zh)] for a, b, c, zh, en in BC_SCALE]


def default_plan(strong, wants, scaled, g, now, lang, cfg):
    """A simple default plan when the config has none: four quarters, a few lines to raise.
    Hours per tier and weeks per step are rules of thumb, stated on the page; write your own under "plan" in the config."""
    if cfg.get('plan'): return cfg['plan']
    t = _T(lang)
    start = dt.date.fromisoformat(now[:10])
    periods = []
    for i in range(4):
        a = start + dt.timedelta(days=91 * i); b = start + dt.timedelta(days=91 * (i + 1) - 1)
        periods.append(dict(id=f'q{i + 1}', n=t(f'第 {i + 1} 季', f'Quarter {i + 1}'), **{'from': a.isoformat(), 'to': b.isoformat()},
                            weeks=13, hours=0, note='', day=2))
    lines = []
    targets = list(dict.fromkeys(strong[:3] + [s for s in wants[:2]]))
    for i, s in enumerate(targets[:5]):
        g0 = g(s); g1 = ORDER[min(GV(g0) + 1, GV('B'))]
        lines.append(dict(id=f'l{i}', n=s, w=5 - i, why=t(f'现在是 {g0}。', f'Now {g0}.'), trains=[],
                          tiers=[dict(h=h, task=t(f'每周 {h} 小时：{z}', f'{h} hours a week: {e}'), ms=[[s, g1, w_]]) for h, w_, z, e in (
                              ((2, 8, '规律地练。', 'practise regularly.'), (4, 5, '练，并记下每次的结果。', 'practise and note each result.'), (7, 5, '练，然后测一次。', 'practise, then take one test.')) if s in scaled else
                              ((2, 8, '保持手感，做一件小的。', 'keep it going, make one small thing.'), (4, 5, '做一件完成的作品。', 'finish one piece.'), (7, 5, '做两件，做完拿去评。', 'finish two pieces, then have them rated.')))]))
    return dict(periods=periods, lines=lines,
                method=t('这是默认规划：接下来四个季度，每条线是一项要往上推的技能。三档时间和每一步需要的周数是经验估计，不是研究结论。想用自己的规划，在配置里写 "plan"。',
                         'This is the default plan: the next four quarters, one line per skill to raise. The three time tiers and the weeks per step are rules of thumb, not research findings. To use your own, add "plan" to the config.'),
                msNote=t('时间只能换来作品，换不来等级。标出来的等级是目标：做完、评过、达到了才算。', 'Hours buy finished work, not levels. The levels shown are targets: they count only once the work is done, rated and good enough.'))
