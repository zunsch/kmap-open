"""命令行：一条命令从导出文件跑到网页。

  python -m kmap run --config kmap.json

每一步的结果都缓存在 work/ 文件夹里；中途断了，再跑同一条命令会接着跑，不会重复花钱。
"""
import argparse, json, os, re, shutil, datetime as dt
from . import ingest, rate, estimate
from .llm import raters_from

HERE = os.path.dirname(__file__)

def slow_of(tree):
    """Leaves under a node marked \"decay\": \"slow\" (motor, artistic, practical skills decay more slowly)."""
    out = set()
    def w(n, slow=False):
        sl = slow or n.get('decay') == 'slow'
        if n.get('t') == 'leaf' and sl: out.add(n['n'])
        for c in n.get('k', []) or []: w(c, sl)
    w(tree); return sorted(out)

def leaves_of(tree):
    out = {}
    def w(n, dom=None):
        d = n.get('dom') or dom
        if n.get('t') == 'leaf': out[n['n']] = d
        for c in n.get('k', []) or []: w(c, d)
    w(tree); return out

PRIV = re.compile(os.environ.get('KMAP_PRIVATE_WORDS', r'suicide|self-harm|porn|password|自杀|自残|色情|密码'))

def main():
    ap = argparse.ArgumentParser(prog='kmap')
    ap.add_argument('cmd', choices=['run', 'ingest', 'map', 'label', 'estimate', 'build', 'levels', 'views', 'correct', 'page', 'check', 'bench', 'app'])
    ap.add_argument('sub', nargs='?', help='bench: fetch, make or score')
    ap.add_argument('--anchors', default='samples', help='bench: folder with the graded samples')
    ap.add_argument('--works', help='bench: folder of .txt essays, the file name is the work id')
    ap.add_argument('--judges', type=int, default=3, help='bench: how many judges')
    ap.add_argument('--skills', help='bench score: JSON {work id: {"date", "skills", "own"}} to write the positions into --data')
    ap.add_argument('--port', type=int, default=47321, help='app: the local port')
    ap.add_argument('--no-window', action='store_true', help='app: start without opening a window')
    ap.add_argument('--config', default='kmap.json')
    ap.add_argument('--data', help="page: a data folder (docs/DATA.md) with one subfolder per language")
    ap.add_argument('--out', default='site', help='page: where to write the site')
    ap.add_argument('--known', help='levels: print the levels as they could be judged on this day (nothing is written)')
    ap.add_argument('--id', help='correct: the record or work to correct')
    ap.add_argument('--set', action='append', default=[], metavar='FIELD=VALUE', help='correct: the right value, e.g. own=ai')
    ap.add_argument('--withdraw', action='store_true', help='correct: the record is not evidence at all')
    ap.add_argument('--restore', action='store_true', help='correct: take a withdrawal back')
    ap.add_argument('--why', help='correct: the reason, shown on the card')
    a = ap.parse_args()
    if a.cmd == 'app':
        from . import app
        if not a.data: raise SystemExit('app needs --data, the data folder')
        try: app.serve(a.data, a.port, not a.no_window)
        except ValueError as e: raise SystemExit('problem: ' + str(e))
        return
    if a.cmd == 'bench':
        from . import bench
        if a.sub == 'fetch': bench.fetch(a.anchors); print('graded samples in', a.anchors); return
        if a.sub == 'make':
            try: n = bench.make(a.anchors, a.works or '', a.out, a.judges)
            except (ValueError, FileNotFoundError) as e: raise SystemExit('problem: ' + str(e))
            print(f'{n} essays; give each judge only its own folder {a.out}/judgeN and keep KEY.json away from them'); return
        if a.sub == 'score':
            try: t, where = bench.score(a.out)
            except ValueError as e: raise SystemExit('problem: ' + str(e))
            print(f"judges on {t['n']} graded samples: agreement {t['qwk']}, within one step {t['near']:.0%}, bias {t['bias']:+.2f}:", 'passed' if t['passed'] else 'NOT passed, no essay is placed')
            if not t['passed']: raise SystemExit(1)
            for w, v in where.items(): print(f"{w}: position {v['scores']}, above school essays {v['beat']['school']}, above final-year A papers {v['beat']['senior']}")
            if a.data and a.skills:
                bench.store(a.data, t, where, json.load(open(a.skills, encoding='utf-8')), dt.date.today().isoformat()); print('written to', a.data)
            return
        raise SystemExit('bench needs fetch, make or score')
    if a.cmd == 'correct':
        from . import levels
        if not (a.data and a.id and a.why and (a.set or a.withdraw or a.restore)): raise SystemExit('correct needs --data, --id, --why and --set, --withdraw or --restore')
        sets = {}
        for x in a.set:
            k, v = x.split('=', 1)
            sets[k] = json.loads(v) if v[:1] in '[{"' or v in ('null', 'true', 'false') else v
        try: ch = levels.correct(a.data, a.id, dt.date.today().isoformat(), a.why, sets or None, True if a.withdraw else False if a.restore else None)
        except ValueError as e: raise SystemExit('not corrected: ' + str(e))
        for n, b, c in ch: print(f'{n}: {b} -> {c}')
        if not ch: print('no level changed')
        print('corrected:', a.id, '(the original line is unchanged; see corrections.jsonl)')
        return
    if a.cmd == 'levels' and a.known:
        try: dt.date.fromisoformat(a.known)
        except ValueError: raise SystemExit('--known needs a date like 2026-03-01')
        from . import levels
        ref = levels._ref_lang(a.data, levels.load(a.data)[0])
        nodes = [n for n, _ in levels._leaves_in_order(json.load(open(os.path.join(a.data, ref, 'kd.json'), encoding='utf-8'))['tree'])]
        then, now_ = levels.compute(a.data, ref, a.known)[0], levels.compute(a.data, ref)[0]
        for i, n in enumerate(nodes):
            at = lambda r: next((g for m, g in reversed(r['tl']) if m <= a.known[:7]), 'F') if r else 'F'
            x, y = at(then.get(i)), at(now_.get(i))
            if x != 'F' or y != 'F': print(f"{n['n']}: judged then {x}" + ('' if x == y else f', with what is known now {y}'))
        return
    if a.cmd == 'views':
        from . import views
        try: views.build(a.data)
        except ValueError as e: raise SystemExit('problem: ' + str(e))
        print('levels and every view written:', a.data)
        return
    if a.cmd == 'levels':
        from . import levels
        try: levels.guide_ok(a.data); levels.advance(a.data)
        except ValueError as e: raise SystemExit('problem: ' + str(e))
        unknown = levels.apply(a.data)
        for s in unknown: print('problem: records name a skill that is not a leaf:', s)
        print('levels written:', a.data)
        if unknown: raise SystemExit(1)
        return
    if a.cmd in ('page', 'check'):
        from .validate import check
        P, W = check(a.data, HERE)
        for w in W: print('warning:', w)
        for p in P: print('problem:', p)
        if P: raise SystemExit(f'{len(P)} problem(s); fix the data before building the page')
        print('data ok:', a.data)
        if a.cmd == 'check': return
        from .shell_export import build_from_folder
        for p in build_from_folder(HERE, a.data, a.out): print('page:', p)
        return
    C = json.load(open(a.config, encoding='utf-8'))
    work = C.get('work', 'work'); os.makedirs(work, exist_ok=True)
    tree = json.load(open(C.get('tree') or os.path.join(HERE, 'data', 'default_tree.json'), encoding='utf-8'))
    L = leaves_of(tree)
    rec_p = os.path.join(work, 'records.jsonl')
    steps = ['ingest', 'map', 'label', 'estimate', 'build'] if a.cmd == 'run' else [a.cmd]
    if 'ingest' in steps:
        n = ingest.run([(x['type'], x['path']) for x in C['inputs']], rec_p); print('records read:', n)
    R = [json.loads(l) for l in open(rec_p, encoding='utf-8')]
    # optional period filter, e.g. "from": "2026-07", "to": "2026-07" (handy for a small first run)
    lo, hi = C.get('from'), C.get('to')
    if lo or hi:
        R = [r for r in R if (not lo or r['date'][:len(lo)] >= lo) and (not hi or r['date'][:len(hi)] <= hi)]
        print('records in period:', len(R))
    raters = raters_from(C.get('raters', 'anthropic:claude-opus-5-5,anthropic:claude-sonnet-5-5,anthropic:claude-haiku-5-5'))
    sk_p = os.path.join(work, 'skills.json')
    if 'map' in steps:
        rate.map_skills(R, list(L), raters[0], sk_p); print('skill mapping done')
    if 'label' in steps:
        rate.label(R, raters, os.path.join(work, 'labels')); print('rating done')
    if 'estimate' in steps or 'build' in steps:
        S = rate.map_skills(R, list(L), raters[0], sk_p)          # from the cache; anything new or changed is asked
        pool, rep, done = rate.merge(R, os.path.join(work, 'labels'), S)
        rcfg = dict(estimate.DEFAULT, **(C.get('rules') or {}), show_excerpts=C.get('show_excerpts', False))
        now = (C.get('now') or dt.date.today().isoformat())[:10]
        off = estimate.offsets(pool, L, rcfg)
        from . import levels
        recs, rates = levels.from_pipeline(R, S, os.path.join(work, 'labels'), pool, done, rcfg, L, rcfg['reflection_skills'], off)
        names_ = list(L)
        fin, _ = levels.compute_core([(n, None) for n in names_], recs, rates, now)
        extra = dict(curves=estimate.curves(rates, L, now), offsets=off, norms=rcfg['norms'])
        lit_ = [f for f in fin.values() if f]
        json.dump(dict(report=rep, **extra), open(os.path.join(work, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('scored pool', len(pool), '| skills lit', len(lit_), '| not measured yet', sum(f['now']['pending'] for f in lit_), '| left out', rep['dropped'], '| agreement', rep['agreement'], '| calibration', off, '| did-it judgments', rep['done'])
    if 'build' in steps:
        # One result: every summary, strength, plan and page below is made from the final levels (kmap/levels.py,
        # the same code an AI agent's data goes through).
        res = {}
        for i, n in enumerate(names_):
            f = fin.get(i)
            if not f: continue
            res[n] = dict(dom=L[n], g=f['now']['g'], tl=f['tl'], pend=f['now']['pending'], why=f['why'], first=f['tl'][0][0], last=f['recs'][-1]['date'][:7],
                          est=(f['why'] or {}).get('v'), n=(f['why'] or {}).get('n', 0), construct='', ext=[], ev=sorted([[r['date'][:10], r['type'], None, r['id']] for r in f['recs']], reverse=True)[:40])
        ex = {}
        if C.get('show_excerpts', False):
            ids = {e[3] for v in res.values() for e in v['ev']}
            for r in R:
                if r['id'] in ids:
                    t = re.sub(r'\s+', ' ', r.get('text') or r.get('title') or '')[:160]
                    ex[r['id']] = '(private content hidden)' if PRIV.search(t) else t
        allm = [v['first'] for v in res.values()] or [dt.date.today().isoformat()[:7]]
        M = [m[:7] for m in estimate.months(min(allm) + '-15', C.get('now') or dt.date.today().isoformat())]
        data = dict(tree=tree, skills=res, curves=extra['curves'], months=M, excerpts=ex, norms=extra['norms'], slow=slow_of(tree),
                    lang=C.get('lang', 'en'), axons=axons_of(S, set(res)))
        out = C.get('out', 'site/index.html'); os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
        style = C.get('style', '3d')            # "3d" (default): glowing 3D map, plus simple.html beside it; "simple": the plain page only
        if style == '3d':
            from . import shell_export
            write_page('viewer.html', data, os.path.join(os.path.dirname(out) or '.', 'simple.html'))
            from . import names, views
            lang = C.get('lang', 'en')
            other_lang = 'en' if lang == 'zh' else 'zh'
            base, ext = os.path.splitext(out)
            pages = {lang: out, other_lang: f'{base}.{other_lang}{ext}'}     # e.g. site/index.html + site/index.en.html
            if C.get('languages'): pages = {k: v for k, v in pages.items() if k in C['languages']}
            dd = os.path.join(work, 'data'); shutil.rmtree(dd, ignore_errors=True)
            for lg in pages:            # the same data folder an AI agent hands in (docs/DATA.md); every view is built from it
                os.makedirs(os.path.join(dd, lg))
                json.dump(dict(tree=names.apply(names.table(tree, lg, work, raters[0] if raters else None), tree, {}, {})[0], tnow=now), open(os.path.join(dd, lg, 'kd.json'), 'w', encoding='utf-8'), ensure_ascii=False)
            levels.write(dd, recs, rates)
            if C.get('guide'):          # goals.json, threads.json, traits.json, refs.json, corrections.jsonl, works.json and works/ (docs/DATA.md)
                shutil.copytree(C['guide'], dd, dirs_exist_ok=True)
            unknown = views.build(dd, dict(C.get('rules') or {}, show_excerpts=C.get('show_excerpts', False)))
            if unknown: print('records name skills that are not leaves:', ', '.join(unknown[:10]))
            from .validate import check
            P, W = check(os.path.join(work, 'data'), HERE)
            for p in P: print('problem:', p)
            if P: raise SystemExit('the pipeline produced inconsistent data; see the problems above')
            from .shell_export import build_page, load_views
            from . import works
            for lg, path in pages.items():
                V = load_views(os.path.join(dd, lg))
                build_page(HERE, *V, path, lang=lg, other=os.path.basename(pages.get('zh' if lg == 'en' else 'en', '')), works=works.pack(dd, lg, V[0]['tree']))
            works.copy_pictures(dd, os.path.dirname(out) or '.')
        else:
            write_page('viewer.html', data, out)

def axons_of(skills_by_record, lit, min_count=2, top=400):
    """Links between skills that were shown by the same record. Only pairs seen at least min_count times."""
    import collections, itertools
    c = collections.Counter()
    for sk in skills_by_record.values():
        for a, b in itertools.combinations(sorted(set(x for x in sk if x in lit)), 2):
            c[(a, b)] += 1
    return [[a, b, n] for (a, b), n in c.most_common(top) if n >= min_count]

def write_page(template, data, path):
    raw = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    html = open(os.path.join(HERE, template), encoding='utf-8').read().replace('/*DATA*/{}', raw)
    open(path, 'w', encoding='utf-8').write(html); print('page written:', path)

if __name__ == '__main__':
    main()
