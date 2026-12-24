"""The page in a real browser: hostile text stays text, the future is not counted, the language link keeps your place."""
import json, os, re
import pytest
from kmap import views, shell_export, levels as L
from test_views import make, rec, MANY, PK
from test_audit import HERE

BAD = '"><img src=x onerror="window.PWNED=1">\''


@pytest.fixture(scope='module')
def browser():
    pw = pytest.importorskip('playwright.sync_api'); libs = os.environ.get('KMAP_LIBS')
    if not libs: pytest.skip('set KMAP_LIBS to a node_modules folder with d3 and three to run this offline')
    with pw.sync_playwright() as p:
        b = p.chromium.launch(args=['--use-angle=swiftshader', '--use-gl=angle', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        def route(r, *_):
            u, D = r.request.url, libs.rstrip('/') + '/'
            if u.startswith('file:'): return r.continue_()
            if 'd3.min.js' in u: return r.fulfill(path=D + 'd3/dist/d3.min.js', content_type='application/javascript')
            if 'three.min.js' in u: return r.fulfill(path=D + 'three/build/three.min.js', content_type='application/javascript')
            m = re.search(r'three@0\.128\.0/(examples/js/.*)', u)
            return r.fulfill(path=D + 'three/' + m.group(1), content_type='application/javascript') if m else r.abort()
        def go(url):
            pg = b.new_page(viewport={'width': 1400, 'height': 860}); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
            pg.route('**/*', route); pg.goto(url); pg.wait_for_timeout(2500); return pg
        yield go
        b.close()


def site(tmp_path, f):
    views.build(f); return ['file://' + p for p in shell_export.build_from_folder(PK, f, str(tmp_path / 'site'))]


def test_hostile_text_is_shown_not_run(tmp_path, browser):
    R = MANY + [dict(id='g', date='2026-01-01', skills=['pots'], type='do', own='own', register='careful', excerpt=BAD, kind='grade', pct=90, letter='A', level=BAD, course=BAD, item=BAD,
                     outside=dict(kind='grade', by=BAD, stage='upper'))]
    goal = dict(id='a', name=BAD, why=BAD, needs=[dict(skill='pots', level='B')], tried=[dict(date='2026-06-01', result='split', note=BAD, measures=[dict(name=BAD, before=1, after=2, unit=BAD)], changed=BAD, new=BAD, self_view=BAD)], cost=BAD, asks=[dict(n=BAD, u='javascript:alert(1)')], relates=[dict(id='a', how=BAD)], options=[dict(id='o', do=BAD, good=BAD, bad=BAD, src=dict(n=BAD, u=BAD))], chosen='o', chosen_why=BAD)
    f = make(tmp_path, R, goals=dict(current='a', goals=[goal]), threads=[dict(id='t', title=BAD, last='2026-06-01', question=BAD, next=BAD, links=[dict(n=BAD, u='javascript:window.PWNED=1')])],
             traits=[{'name': BAD, 'scope': BAD, 'for': ['r0'], 'test': BAD}], refs={'pots': [dict(level='B', name=BAD, url='javascript:1', note=BAD)]})
    for l in ('zh', 'en'):
        K = json.load(open(os.path.join(f, l, 'kd.json'))); K['tree']['k'][0]['k'][0]['k'][1]['n'] += BAD; json.dump(K, open(os.path.join(f, l, 'kd.json'), 'w'))
    for u in site(tmp_path, f):
        pg = browser(u)
        pg.evaluate("()=>{NODES.filter(n=>n.kind==='leaf').forEach(n=>select(n));document.querySelectorAll('.tabs button').forEach(b=>b.click())}"); pg.wait_for_timeout(1200)
        for m in ('ov', 'line', 'bars', 'growth'): pg.evaluate("m=>{const b=document.querySelector(`#vg [data-m=${m}]`);if(b)b.click()}", m); pg.wait_for_timeout(300)
        pg.evaluate("()=>document.querySelectorAll('#gChart g').forEach(g=>g.dispatchEvent(new MouseEvent('mouseenter')))"); pg.wait_for_timeout(300)
        assert pg.evaluate('window.PWNED') is None and pg.evaluate("document.querySelectorAll('img[src=x],a[href^=\"javascript\"]').length") == 0 and pg.errs == []


@pytest.mark.parametrize('recs', [[], [rec('a', '2026-01-01', 'pots', 'ask')], MANY])
def test_small_data_has_no_page_errors(tmp_path, browser, recs):
    for u in site(tmp_path, make(tmp_path, recs)):
        pg = browser(u); pg.evaluate("document.querySelectorAll('.tabs button').forEach(b=>b.click())"); pg.wait_for_timeout(900); assert pg.errs == []


def test_the_future_is_not_counted_and_the_language_link_keeps_the_place(tmp_path, browser):
    u = [x for x in site(tmp_path, make(tmp_path, MANY)) if x.endswith('index.html')][0]; pg = browser(u)
    state = "()=>{const S=levelAt(TT);return [S.xp,S.lv,S.lit,S.rank,JSON.stringify(S.attrs)]}"
    a = pg.evaluate(state); pg.evaluate("()=>{tlR.value=tlR.max;tlR.oninput()}"); pg.wait_for_timeout(300); assert pg.evaluate(state) == a
    pg.evaluate("()=>{tlR.value=nowIdx-3;tlR.oninput();select(NODES.find(n=>n.side==='L'&&n.lid==='wood'))}"); m = pg.evaluate('TT')
    pg.click('.top .lng'); pg.wait_for_timeout(3000)
    assert pg.evaluate('[TT,window.__sel&&window.__sel.lid]') == [m, 'wood'] and pg.errs == []


def test_every_control_on_the_grade_axis_does_something_and_levels_are_not_subtracted(tmp_path, browser):
    """2026-12-22: buttons shown on the overview did nothing, and a grade 9 mark was subtracted from a college mark."""
    f = make(tmp_path, MANY); us = site(tmp_path, f); p = os.path.join(f, 'zh', 'grades.json'); G = json.load(open(p))
    m = lambda d, v, lv: dict(src='s', sub='Art', course='c', d=d, v=v, raw=str(v), letter='', prof=False, gr=lv, lv=lv, task='')
    c = lambda sub, a, b, se: [dict(src='e', sub=sub, course='', d=d, v=v, n=6, se=se) for d, v in (('2025-01-15', a), ('2026-01-15', b))]
    G['school'] = [m('2023-02-15', 62, 'Grade 9'), m('2026-12-01', 95, 'Year 1')]; G['ability'] = dict(curves=c('Up', 2.0, 2.6, .05) + c('Noise', 2.4, 2.2, .1), pts=[], rows=[dict(k='evidence', v=1.6, n=9), dict(k='issue', v=2.4, n=9)])
    json.dump(G, open(p, 'w')); pg = browser('file://' + [x for x in shell_export.build_from_folder(PK, f, str(tmp_path / 's2')) if x.endswith('index.html')][0])
    pg.click('.tabs button[data-v=vg]'); pg.wait_for_timeout(500); look = lambda: pg.evaluate("document.getElementById('gChart').innerHTML+document.getElementById('gKpi').innerHTML")
    shown = lambda: pg.evaluate("[...document.querySelectorAll('#vg .ctl')].filter(e=>e.offsetHeight).map(e=>e.querySelector('#gSub')?'sub':e.querySelector('#gSrc')?'src':e.querySelector('#gT')?'time':'art')")
    assert 'sub' not in shown() and 'src' not in shown() and 'time' in shown()
    for v in ('line', 'bars', 'growth'):
        pg.click(f'#gMode button[data-m={v}]'); pg.wait_for_timeout(1500); a = look(); assert {'sub', 'src'} <= set(shown())
        pg.click('#gSub .chip >> nth=0'); pg.wait_for_timeout(1500); assert look() != a, v; pg.click('#gAll'); pg.wait_for_timeout(300)
    t = pg.inner_text('#gChart'); assert '+33' not in t and '在误差里' in t and '进步了' in t and t.count('下降') == 0 and '用证据支撑' in pg.inner_text('#gRead') and pg.errs == []


def test_who_i_am_has_pages_and_the_goal_is_a_button(tmp_path, browser):
    f = make(tmp_path, MANY); g = dict(id='g', name=dict(zh='写一篇', en='Write'), needs=[dict(skill='wood', level='B')], options=[dict(id='a', do=dict(zh='先做一把椅子', en='Make a chair'), good=dict(zh='快', en='fast'), bad=dict(zh='小', en='small'))], chosen='a', chosen_why='x'); json.dump(dict(goals=[g]), open(os.path.join(f, 'goals.json'), 'w'))
    pg = browser([x for x in site(tmp_path, f) if x.endswith('index.html')][0]); pg.click('.tabs button[data-v=vi]'); pg.wait_for_timeout(600); H = []
    for p in ('ov', 'next', 'ab', 'mind', 'trait'):
        pg.click(f'#idnav button[data-p={p}]'); pg.wait_for_timeout(200); H.append(pg.evaluate("[...document.querySelectorAll('#vi .card,#vi .hero')].filter(e=>e.offsetHeight).length"))
    assert sum(H) == pg.evaluate("document.querySelectorAll('#vi .card,#vi .hero').length") and H[0] and H[1]
    pg.click('#idnav button[data-p=next]'); pg.click('.gc button'); assert '先做一把椅子' in pg.inner_text('.gsx >> nth=-1'); assert '✓' in pg.inner_text('.gc .on') and pg.evaluate("JSON.parse(localStorage.getItem('km_goal'))") == 'g' and pg.errs == []


def test_rows_and_spread():
    from kmap import estimate as E
    p = lambda i, own='own': dict(work=str(i), date='2026-01-0%d' % i, rows='critical', own=own, scores=[[3, 1, 2, 2, 2], [3, 2, 2, 2, 2]], skills=['x'])
    assert E.rows([p(1), p(2)]) == [] and E.rows([p(1), p(2), p(3, 'ai')]) == []
    r = E.rows([p(1), p(2), p(3)]); assert [x['v'] for x in r] == [3, 1.5, 2, 2, 2] and r[1]['k'] == 'evidence' and r[1]['n'] == 3


def test_final_course_grades_decide_the_month_and_the_year(tmp_path, browser):
    """2026-12-24: a term average mixed assignments with final grades, so it did not match the school's own GPA."""
    f = make(tmp_path, MANY); us = site(tmp_path, f); p = os.path.join(f, 'zh', 'grades.json'); G = json.load(open(p))
    row = lambda d, v, le, **k: dict(src='S', sub='Art', course='C', d=d, v=v, raw=str(v), letter=le, prof=False, gr='Y1', lv='Y1', sys='x', **k)
    G['school'] = [row('2026-10-10', 95, 'A'), row('2026-12-01', 60, 'C'), row('2026-12-20', 95, 'A', final=True, gp=4), row('2026-12-20', 88, 'A', final=True, gp=3.6)]; G['t0'], G['t1'] = '2026-09', '2026-12'
    json.dump(G, open(p, 'w')); pg = browser('file://' + [x for x in shell_export.build_from_folder(PK, f, str(tmp_path / 's2')) if x.endswith('index.html')][0])
    pg.click('.tabs button[data-v=vg]'); pg.wait_for_timeout(1500); t = pg.text_content('#gChart')      # finals (4 + 3.6) / 2; the C assignment stays out
    assert '3.80' in t and 'Y1 3.8' in t and pg.errs == []
