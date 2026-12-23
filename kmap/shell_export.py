"""Build the data the 3D map page reads (the same format as the original knowledge map) from kmap's results.

Nothing here is about one person: every number comes from the records, the skill mapping and the estimated levels.
"""
import collections, itertools, datetime as dt, json, os, re

ORDER = 'FEDCBAS'
GV = lambda g: max(0, ORDER.index(g)) if g in ORDER else 0


def _tree(node, res, depth=0, dom=None, ev_of=None):
    """kmap tree -> page tree. Types: root / hub / cat (a domain, shown as a glass box) / branch / leaf."""
    d = dict(n=node['n'])
    if node.get('t') == 'leaf':
        s = res.get(node['n'])
        d.update(t='leaf', id=node.get('id') or node['n'], dom=dom, g=s['g'] if s else 'F', tl=[[m, g] for m, g in (s['tl'] if s else [])])
        if s:
            ev = ev_of.get(node['n'], [])
            d['why0'] = [s['first'], ev[0][1] if ev else '']
            d['last'] = s['last']
            d['i'] = dict(cap=s['g'], q=None, ev=len(ev), note='')
            if ev:
                d['e1'] = [ev[0][0], ev[0][2]]
                d['e2'] = [ev[-1][0], ev[-1][2]]
                d['en'] = len(ev)
        return d
    dm = node.get('dom') or dom
    kids = [_tree(c, res, depth + 1, dm, ev_of) for c in node.get('k', []) or []]
    leaves = []
    def walk(x):
        if x.get('t') == 'leaf': leaves.append(x)
        for c in x.get('k', []) or []: walk(c)
    for c in kids: walk(c)
    lit = sum(1 for l in leaves if l['g'] != 'F')
    best = max([GV(l['g']) for l in leaves] or [0])
    t = 'root' if depth == 0 else ('cat' if node.get('dom') else ('hub' if depth == 1 else 'branch'))
    d.update(t=t, k=kids, g=ORDER[best] if t == 'branch' else 'F', tot=len(leaves), lit=lit)
    if node.get('dom'): d['dom'] = node['dom']
    return d


def export(tree, res, records, skills_of, done, months, now, cfg, excerpts=None, lang='zh', lab=None, curves=None, show_titles=False):
    zh = lang == 'zh'
    hidden = ('(private content hidden)', '（隐私内容已隐藏）')
    excerpts = {k: (hidden[1] if zh else hidden[0]) if v in hidden else v for k, v in (excerpts or {}).items()}
    leaf_dom = {}
    def walk(n, dom=None):
        dm = n.get('dom') or dom
        if n.get('t') == 'leaf': leaf_dom[n['n']] = dm
        for c in n.get('k', []) or []: walk(c, dm)
    walk(tree)
    rec = {r['id']: r for r in records}
    # ties are broken by place in the tree, never by a translated name, so every language picks the same items
    pos = {s: k for k, s in enumerate(leaf_dom)}; dpos = {d: k for k, d in enumerate(dict.fromkeys(leaf_dom.values()))}

    # evidence per skill, oldest first: (date, source, short text)
    ev_of = collections.defaultdict(list)
    for rid, sk in skills_of.items():
        r = rec.get(rid)
        if not r: continue
        for s in sk:
            ev_of[s].append((r['date'][:10], r.get('source', ''), excerpts.get(rid, ''), rid))
    for v in ev_of.values(): v.sort()

    lit = {s for s, x in res.items() if x['g'] != 'F'}
    g = lambda s: res[s]['g'] if s in res else 'F'
    # an unmeasured letter only says how often something was done, so it ranks as "did it" (D) when ability is compared
    # and work that only an AI wrote ranks as touched (E)
    ab = lambda s: 'E' if (res.get(s, {}).get('why') or {}).get('basis') == 'ai' else min(g(s), 'D', key=GV) if res.get(s, {}).get('pend') else g(s)
    lab = lab or {}
    # a work: something the person made or did, in their own words or hands (not a question, a plan, or AI or quoted text)
    made = lambda rid: bool(done.get(rid)) and rec[rid].get('kind') != 'grade' and (rec[rid].get('kind') == 'image' or (lab.get(rid) or {}).get('own') is not False)

    # --- domain pairs that met in the same piece of work ("syn") ---
    pair = collections.defaultdict(list)
    for rid, sk in skills_of.items():
        r = rec.get(rid)
        if not r or not made(rid): continue
        doms = sorted({leaf_dom.get(s) for s in sk if leaf_dom.get(s) and s in lit}, key=dpos.get)
        for a, b in itertools.combinations(doms, 2):
            pair[(a, b)].append((r['date'][:10], [s for s in sk if s in lit]))
    syn = []
    for (a, b), works in sorted(pair.items(), key=lambda kv: (-len(kv[1]), dpos[kv[0][0]], dpos[kv[0][1]])):
        dates = sorted(w[0] for w in works)
        span = (dt.date.fromisoformat(dates[-1]) - dt.date.fromisoformat(dates[0])).days
        cap = 'C' if len(works) >= 2 and span >= 45 else 'D'
        used = collections.Counter(s for _, sk in works for s in sk).most_common(8)
        top = sorted((GV(ab(s)) for s, _ in used[:6]), reverse=True)
        q = ORDER[top[len(top) // 2]] if top else 'D'
        syn.append(dict(n=f'{a} × {b}', doms=[a, b], g=min(cap, q, key=GV), cap=cap, q=q, works=len(works), span=span,
                        first=dates[0], last=dates[-1], ext=False, p=[s for s, _ in used]))
    syn = syn[:12]

    # --- strongest skills and their combinations ("sc") ---
    strong = sorted(lit, key=lambda s: (-GV(ab(s)), -GV(g(s)), pos[s]))
    floor = 'C' if sum(1 for s in strong if GV(ab(s)) >= GV('C')) >= 4 else 'D'
    core = [s for s in strong if GV(ab(s)) >= GV(floor)][:9]
    own_works = [sk for rid, sk in skills_of.items() if rid in rec and made(rid)]
    co = collections.Counter()
    for sk in own_works:
        for a, b in itertools.combinations(sorted(set(sk) & set(core), key=pos.get), 2): co[(a, b)] += 1
    crossed = {tuple(x['doms']) for x in syn}
    combos = {'做过': [], '相邻': [], '没碰过': []}
    for k in (2, 3):
        for m in itertools.combinations(core, k):
            doms = {leaf_dom.get(s) for s in m}
            if len(doms) < 2: continue
            pairs = list(itertools.combinations(sorted(m, key=pos.get), 2))
            dn = sum(1 for p in pairs if co[p] > 0) / len(pairs)
            together = any(set(m) <= set(sk) for sk in own_works)     # one finished or hands-on record shows them all
            lv = '做过' if together else ('相邻' if any(tuple(sorted((leaf_dom.get(a), leaf_dom.get(b)), key=dpos.get)) in crossed for a, b in pairs) else '没碰过')
            combos[lv].append(dict(m=list(m), g=min((ab(s) for s in m), key=GV), near=dn, dn=dn, doms=sorted(doms, key=dpos.get)))
    sccount = {k: len(v) for k, v in combos.items()}
    def pick(L, n=4):
        out = []
        for c in sorted(L, key=lambda c: (-GV(c['g']), -len(c['m']))):
            if all(len(set(c['m']) & set(o['m'])) <= 1 for o in out): out.append(c)
            if len(out) >= n: break
        return out
    sc = {k: pick(v) for k, v in combos.items()}

    # --- links between skills used together ---
    axc = collections.Counter()
    for sk in skills_of.values():
        for a, b in itertools.combinations(sorted(set(s for s in sk if s in lit), key=pos.get), 2): axc[(a, b)] += 1
    axons = [[a, b, n] for (a, b), n in axc.most_common(400) if n >= 2]

    regions = []
    def reg(n):
        if n.get('dom') and n.get('t') != 'leaf': regions.append([n['n'], [n['n']]])
        for c in n.get('k', []) or []: reg(c)
    reg(tree)

    best_syn = max(syn, key=lambda x: (GV(x['g']), x['works']), default=None)
    if zh:
        dsum = (f"按证据，你最强的领域交叉是「{best_syn['n']}」（{best_syn['g']}，{best_syn['works']} 件作品同时用到两边）。"
                if best_syn else '证据里还没有跨领域的作品。')
    else:
        dsum = (f"By the evidence, your strongest crossing of fields is \"{best_syn['n']}\" ({best_syn['g']}, {best_syn['works']} works use both)."
                if best_syn else 'The evidence has no work that crosses fields yet.')

    page_tree = _tree(tree, res, 0, None, ev_of)
    page_tree['n'] = page_tree.get('n') or 'kmap'
    KD = dict(tree=page_tree, syn=syn, dir=cfg.get('directions', []), strong=[dict(n=s, g=g(s), dom=leaf_dom.get(s), pm='') for s in strong],
              dsum=dsum, meta=dict(made=now[:10], src=(f'kmap，{len(records)} 条记录' if zh else f'kmap, {len(records)} records')), latent=[],
              backtest=dict(top=[], hit_top=0, hit_rest=0, n_rest=0, cut=''), sc=sc, sccount=sccount, scn=len(core),
              id={}, tnow=now[:10], plan={}, idt={}, axons=axons, regions=regions, months=months)

    # --- card data: activity per month, what was done vs only asked/planned ---
    CARD = {}
    for s in res:
        ev = ev_of.get(s, [])
        m = collections.Counter(d[:7] for d, *_ in ev)
        d_ = [[d, t or src] for d, src, t, rid in ev if done.get(rid)][-12:]
        w_ = [[d, t or src] for d, src, t, rid in ev if not done.get(rid)][-12:]
        CARD[s] = dict(m=dict(m), i=round(min(1.0, len(ev) / 20), 3), d=d_, w=w_, p=None, k='', pre=None, st='')
    EVX = {rid: t for rid, t in excerpts.items()}
    from . import insight
    more, FORE, ARCH, GRADES, pj, fore_by = insight.build(tree, res, records, skills_of, lab or {}, curves or {}, now, lang, cfg, syn,
                                                            strong, show_titles=show_titles)
    KD.update(more)
    for s, c in CARD.items():
        x = fore_by.get(s)
        if x: c.update(p=x['p'], k=x['k'], st=x['st'])
        if s in pj: c['pj'] = pj[s]
    for s, v in pj.items():
        CARD.setdefault(s, dict(m={}, i=0, d=[], w=[], p=None, k='', pre=None, st=''))['pj'] = v
    return KD, CARD, EVX, dict(FORE=FORE, ARCH=ARCH, GRADES=GRADES)


def load_views(d):
    """The six view files of one language folder, in build_page's order."""
    f = lambda n, x: json.load(open(os.path.join(d, n + '.json'), encoding='utf-8')) if os.path.exists(os.path.join(d, n + '.json')) else x
    return f('kd', {}), f('card', {}), f('evx', {}), dict(FORE=f('fore', {}), ARCH=f('arch', {}), GRADES=f('grades', None))


def build_page(here, KD, CARD, EVX, extra, path, lang='zh', other=None, works=None):
    """Fill the page template with data. Data is escaped so text can never break out of the script block.
    lang 'en' swaps every visible Chinese string for English (shell_i18n). other: file name of the page in the other language."""
    from . import shell_i18n
    j = lambda o: json.dumps(o, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    S = os.path.join(here, 'shell')
    def rd(f):
        t = open(os.path.join(S, f), encoding='utf-8').read()
        return shell_i18n.to_en(f, t) if lang == 'en' else t
    # one pass each, so text inside the data is never re-scanned for placeholders
    card = re.sub(r'__(CARD|EVX)__', lambda m: j(CARD if m.group(1) == 'CARD' else EVX), rd('card.js'))
    X = extra or {}
    G = X.get('GRADES') or dict(school=[], ability=dict(curves=[], pts=[]), art=dict(pts=[], ex=[], curve=[], off=[]))
    sub = lambda f, d: re.sub(r'__(' + '|'.join(d) + r')__', lambda m: d[m.group(1)], rd(f))
    parts = dict(PLAN=rd('plan.js'), DATA=j(KD), CARD_JS=card, REGION_JS=rd('region.js'), ANIM_JS=rd('anim.js'),
                 RESEARCH=rd('research.js'), IDVIEW=rd('idview.js'), UI_JS=rd('ui.js'), PATH_JS=rd('path.js').replace('__PATHTXT__', j(json.load(open(os.path.join(S, f'path.{lang}.json'), encoding='utf-8')))), GROW_JS=rd('grow.js'),
                 FORE_JS=sub('fore.js', dict(FORE=j(X.get('FORE') or {}))), ARCH_JS=sub('arch.js', dict(ARCH=j(X.get('ARCH') or {}))),
                 GRADES_JS=sub('grades.js', dict(GSCHOOL=j(G['school']), GABIL=j(G['ability']), GART=j(G['art']), GRANGE=j([G.get('t0', ''), G.get('t1', '')]), GOPT=j(dict(G.get('opt') or {}, scale=G.get('scale') or [])))))
    parts['WORKS_JS'] = sub('works.js', dict(WORKS=j(works or dict(groups=[], works=[])), WORKSTXT=j(json.load(open(os.path.join(S, f'works.{lang}.json'), encoding='utf-8')))))
    txd = json.load(open(os.path.join(S, f'txd.{lang}.json'), encoding='utf-8'))
    FONT = {'zh': ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource-variable/inter@5.0.16/index.css">', '14px/1.5 "Inter Variable",Inter,'),
            'en': (''.join(f'<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/barlow-semi-condensed@5.3.1/{w}.css">' for w in (400, 500, 600, 700)), '15px/1.5 "Barlow Semi Condensed",')}[lang]
    parts.update(TXD=j(txd), FONTLINK=FONT[0], FONTCSS=FONT[1])
    out = re.sub(r'__(PLAN|RESEARCH|IDVIEW|FORE_JS|ARCH_JS|GRADES_JS|GROW_JS|UI_JS|PATH_JS|WORKS_JS|DATA|CARD_JS|REGION_JS|ANIM_JS|TXD|FONTLINK|FONTCSS)__',
                 lambda m: parts.get(m.group(1), ''), rd('v4.html'))
    link = ('English' if lang == 'zh' else '中文') if other else ''
    out = out.replace('<a class="lng" href="__OTHER_HREF__">__OTHER_LABEL__</a>',
                      f'<a class="lng" href="{other}">{link}</a>' if other else '')
    open(path, 'w', encoding='utf-8').write(out)
    print('page written:', path)


def build_from_folder(here, folder, out_dir, langs=('zh', 'en'), pictures=True):
    """Build the page straight from a data folder (see docs/DATA.md). Each language has its own subfolder
    <folder>/<lang>/ with kd.json, card.json, evx.json, fore.json, arch.json, grades.json; missing files are treated as empty.
    This is how a page made by any producer (kmap's own pipeline, an AI agent, a hand-made export) becomes a site."""
    from . import works
    have = [l for l in langs if os.path.exists(os.path.join(folder, l, 'kd.json'))]
    names = {l: ('index.html' if i == 0 else f'index.{l}.html') for i, l in enumerate(have)}
    os.makedirs(out_dir, exist_ok=True)
    for l in have:
        other = next((names[o] for o in have if o != l), None)
        V = load_views(os.path.join(folder, l))
        build_page(here, *V, os.path.join(out_dir, names[l]), lang=l, other=other, works=works.pack(folder, l, V[0]['tree'], edit=not pictures))
    if pictures: works.copy_pictures(folder, out_dir)
    return [os.path.join(out_dir, names[l]) for l in have]
