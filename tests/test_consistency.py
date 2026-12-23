"""Consistency checks for the built page.

Method: one source of truth per number ("Every piece of knowledge must have a single, unambiguous,
authoritative representation", Hunt and Thomas, The Pragmatic Programmer). The page computes level, XP,
lit count, attributes and work direction once (levelAt / idState); every view that shows them must
agree with that source at every point on the timeline. These tests check those invariants, plus that
no date or count from one person's data is hard-coded in the page shell.

Run: python -m pytest -q tests   (the browser checks need playwright and are skipped without it)
"""
import json, os, re, subprocess, sys
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHELL = os.path.join(ROOT, 'kmap', 'shell')
DEMO = os.path.join(ROOT, 'examples', 'demo')


def test_shell_has_no_hard_coded_months():
    """Dates must come from the data (KD.months, TNOW), never from one person's timeline."""
    bad = []
    for f in os.listdir(SHELL):
        if not f.endswith(('.js', '.html')): continue
        s = open(os.path.join(SHELL, f), encoding='utf-8').read()
        s = re.sub(r'https?://\S+', '', s)
        for m in re.finditer(r"['\"`](20\d\d-[01]\d)", s):
            bad.append(f'{f}: {s[max(0, m.start() - 40):m.end() + 10]!r}')
        for m in re.finditer(r'idxDate\(48\)|tlR\.max=48|nowIdx=36', s):
            bad.append(f'{f}: fixed timeline length {m.group(0)}')
    assert not bad, '\n'.join(bad)


def test_english_page_has_no_chinese_left():
    sys.path.insert(0, ROOT)
    from kmap import shell_i18n
    for f in os.listdir(SHELL):
        if f.endswith(('.js', '.html')):
            shell_i18n.to_en(f, open(os.path.join(SHELL, f), encoding='utf-8').read())


@pytest.fixture(scope='module')
def built():
    r = subprocess.run([sys.executable, '-m', 'kmap', 'run', '--config', os.path.join(DEMO, 'kmap.json')],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    site = os.path.join(DEMO, 'site')
    return [os.path.join(site, f) for f in ('index.html', 'index.zh.html') if os.path.exists(os.path.join(site, f))]


AUDIT_JS = r"""(T)=>{setTime(T);document.querySelector('button[data-v="vi"]').click();if(window.renderTop)renderTop();
 const L=levelAt(T),S=idState(T),top=document.getElementById('idtop'),tx=top?top.innerText:'';
 return {src:{lv:Math.floor(L.xp/10),lit:L.lit,tot:L.tot,cls:S.main?S.main.p.cls:null,attrs:L.attrs.map(a=>[a[0],+(+a[1]).toFixed(1)])},
  node:idNodes[3]?idNodes[3].n:null,
  hero:{lv:(tx.match(/(?:LEVEL|等级)\s*\n?\s*(\d+)/)||[])[1]||null,lit:(tx.match(/(?:lit|点亮)\s*(\d+)\/(\d+)/)||[]).slice(1).join('/'),
   pills:[...top.querySelectorAll('.sub span')].map(s=>s.innerText),radar:[...top.querySelectorAll('svg.rad text')].map(t=>t.textContent.trim())}}}"""


def test_views_agree_across_the_timeline(built):
    pw = pytest.importorskip('playwright.sync_api')
    problems = []
    with pw.sync_playwright() as p:
        b = p.chromium.launch(args=['--use-angle=swiftshader', '--use-gl=angle', '--enable-unsafe-swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'])
        for page in built:
            pg = b.new_page(viewport={'width': 1400, 'height': 860})
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            libs = os.environ.get('KMAP_LIBS')  # optional local node_modules folder when the CDN is unreachable
            if libs:
                L = libs.rstrip('/') + '/'
                def route(r, *_):
                    u = r.request.url
                    if u.startswith('file:'): return r.continue_()
                    if 'd3.min.js' in u: return r.fulfill(path=L + 'd3/dist/d3.min.js', content_type='application/javascript')
                    if 'three.min.js' in u: return r.fulfill(path=L + 'three/build/three.min.js', content_type='application/javascript')
                    m = re.search(r'three@0\.128\.0/(examples/js/.*)', u)
                    if m: return r.fulfill(path=L + 'three/' + m.group(1), content_type='application/javascript')
                    return r.abort()
                pg.route('**/*', route)
            pg.goto('file://' + page); pg.wait_for_timeout(4000)
            if not pg.evaluate("typeof levelAt==='function'"):
                pytest.skip('page scripts did not load (offline libraries?)')
            months = pg.evaluate('MOS0')
            for T in sorted({months[0], months[len(months) // 2], months[-1]}):
                T = T + '-15'
                o = pg.evaluate(AUDIT_JS, T); s = o['src']
                if o['node'] and not o['node'].startswith(f"Lv {s['lv']} "): problems.append(f'{page} {T}: 3D node {o["node"]} vs Lv {s["lv"]}')
                if o['hero']['lv'] and int(o['hero']['lv']) != s['lv']: problems.append(f'{page} {T}: hero Lv {o["hero"]["lv"]} vs {s["lv"]}')
                if o['hero']['lit'] and o['hero']['lit'] != f"{s['lit']}/{s['tot']}": problems.append(f'{page} {T}: lit {o["hero"]["lit"]}')
                if s['cls'] and not any(s['cls'] in x for x in o['hero']['pills']): problems.append(f'{page} {T}: work direction {s["cls"]} missing from hero')
                for d, v in s['attrs']:
                    r = [x for x in o['hero']['radar'] if x.startswith(d + ' ')]
                    if r and abs(float(r[0].split()[-1]) - v) > .051: problems.append(f'{page} {T}: radar {r[0]} vs {v}')
            problems += [f'{page}: page error {e}' for e in errs]
            pg.close()
        b.close()
    assert not problems, '\n'.join(problems)
