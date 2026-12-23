"""The works page (kmap/works.py): a list to look at, only files inside works/, and no effect on any level."""
import json, os, shutil, threading, http.server, urllib.request, urllib.error
import pytest
from kmap import app, shell_export, validate, views, works
from test_views import PK
from test_guide import folder, rec
from test_browser import browser        # noqa: F401 (fixture)

PNG = bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c63f8cfc0f01f00050001ff89993d1d0000000049454e44ae426082')
BAD = '"><img src=x onerror="window.PWNED=1">\''


def add(d, **k):
    os.makedirs(os.path.join(d, 'works', 'a b'), exist_ok=True)
    for n in ('1.png', 'a b/2.png'): open(os.path.join(d, 'works', n), 'wb').write(PNG)
    open(os.path.join(d, 'works', 't.txt'), 'w', encoding='utf-8').write('One two three.\n</script>' + BAD)
    leaf = 'hc'
    W = [dict(id='obj', kind='object', title={'en': 'A chair', 'zh': '一把椅子'}, date='2025-03', material='oak', own='own', skills=[leaf], images=['works/1.png', 'works/a b/2.png'], scores=[dict(v='A', by='Teacher')]),
         dict(id='txt', kind='text', title=BAD, own='ai', texts=[dict(file='works/t.txt')])]
    W[0].update(k); json.dump(dict(works=W), open(os.path.join(d, 'works.json'), 'w', encoding='utf-8')); return leaf


@pytest.fixture
def d(tmp_path):
    f = folder(tmp_path, [rec('r1', '2025-01-10')]); views.build(f); return f


def test_wrong_works_are_named(d):
    add(d); assert validate.check(d, PK)[0] == []
    for k, say in ((dict(kind='music'), 'kind'), (dict(date='2025-13'), 'date'), (dict(date='soon'), 'date'), (dict(skills=['Nothing']), 'not a skill'), (dict(images=['works/no.png']), 'no picture'), (dict(images=['works/../kd.png']), 'no picture'),
                   (dict(scores=[dict(v='A')]), 'who gave it'), (dict(own='me'), 'own must'), (dict(group='x'), 'no group'), (dict(id='txt'), 'twice'), (dict(id='a b'), 'id of letters')):
        add(d, **k); P = validate.check(d, PK)[0]; assert any(say in p for p in P), (k, P)


def test_only_pictures_inside_the_folder(d, tmp_path):
    add(d); open(os.path.join(d, 'secret.png'), 'wb').write(PNG); open(os.path.join(d, 'works', 'x.json'), 'w').write('{}')
    for p in ('works/../secret.png', 'secret.png', 'works/x.json', 'works/t.txt', '/etc/passwd', 'works\\..\\secret.png', 'works//etc/x.png', None): assert works.picture(d, p) is None, p
    assert works.picture(d, 'works/a b/2.png')


def test_size_counts_words_and_characters(): assert (works.size("Don't stop, 2 cats"), works.size('我写完了。OK')) == (3, 5)


def test_works_change_no_level(d):
    before = [open(os.path.join(d, l, 'kd.json'), encoding='utf-8').read() for l in ('en', 'zh') if os.path.exists(os.path.join(d, l, 'kd.json'))]
    add(d); b = app.Book(d); shutil.rmtree(b.site)
    assert before == [open(os.path.join(d, l, 'kd.json'), encoding='utf-8').read() for l in ('en', 'zh') if os.path.exists(os.path.join(d, l, 'kd.json'))]


def test_the_app_shows_pictures_to_its_own_page_only(d):
    add(d); b = app.Book(d); srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), None); port = srv.server_address[1]
    srv.RequestHandlerClass = app.handler(b, 'k', port, {}); threading.Thread(target=srv.serve_forever, daemon=True).start()
    def get(p, **h):
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f'http://127.0.0.1:{port}{p}', headers=h)) as r: return r.status, r.headers['Content-Type']
        except urllib.error.HTTPError as e: return e.code, ''
    try:
        assert get('/works/a%20b/2.png', **{'Sec-Fetch-Site': 'same-origin'}) == (200, 'image/png')
        assert get('/works/1.png', **{'Sec-Fetch-Site': 'cross-site'})[0] == 404
        assert get('/works/1.png', Host='evil.example')[0] == 403
        assert get('/works/..%2Fworks.json')[0] == 404 and get('/works/%2e%2e/records.jsonl')[0] == 404
    finally: srv.shutdown(); srv.server_close(); shutil.rmtree(b.site)


def test_the_page(d, browser, tmp_path):
    leaf = add(d); out = str(tmp_path / 'site'); pages = shell_export.build_from_folder(PK, d, out)
    assert os.path.isfile(os.path.join(out, 'works', 'a b', '2.png'))
    for p in pages:
        pg = browser('file://' + p); pg.evaluate("document.querySelector('.tabs button[data-v=vw]').click()")
        assert pg.locator('#vw .kwc').count() == 1; pg.click('#vw .kwc')
        assert pg.evaluate("document.querySelector('#vw .kpic').naturalWidth") == 1; pg.click('#vw [data-p="1"]'); pg.wait_for_function("document.querySelector('#vw .kpic').src.endsWith('2.png')&&document.querySelector('#vw .kpic').complete&&document.querySelector('#vw .kpic').naturalWidth==1")
        pg.keyboard.press('Escape'); assert pg.locator('#vw .kwc').count() == 1
        pg.click('#vw [data-k=text]'); pg.click('#vw .kwr'); assert BAD in pg.inner_text('#vw .kfull') and BAD in pg.inner_text('#vw h2')
        pg.evaluate("window.__work('obj')"); pg.click('#vw .ksk'); pg.wait_for_selector('.wk [data-w=obj]'); assert not pg.evaluate("document.getElementById('v3').hidden")
        pg.click('.wk [data-w=obj]'); assert pg.locator('#vw .kpic').count() == 1
        assert not pg.evaluate('window.PWNED') and not pg.errs; pg.close()


def test_no_works_says_how(d, browser, tmp_path):
    p = shell_export.build_from_folder(PK, d, str(tmp_path / 's'))[0]; pg = browser('file://' + p); pg.evaluate("document.querySelector('.tabs button[data-v=vw]').click()")
    assert 'works.json' in pg.inner_text('#vw') and not pg.errs; pg.close()
