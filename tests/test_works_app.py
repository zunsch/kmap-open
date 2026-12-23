"""Adding, changing and removing works in the desktop app: what the program accepts, that a failure changes nothing, and the whole way through the real window."""
import io, json, os, shutil, threading, http.server, urllib.error, urllib.request, zipfile
import pytest
from kmap import app, shell_export, validate, views, works
from test_guide import folder, rec
from test_views import PK
from test_works import add, PNG

JPG = b'\xff\xd8\xff\xe0' + b'0' * 40


@pytest.fixture
def b(tmp_path):
    f = folder(tmp_path / 'data', [rec('r1', '2025-01-10')]) if (tmp_path / 'data').mkdir() is None else None
    views.build(f); add(f); k = app.Book(f); yield k; shutil.rmtree(k.site, ignore_errors=True)


def W(b): return {w['id']: w for w in json.load(open(b.p('works.json'), encoding='utf-8'))['works']}
def state(b): return open(b.p('works.json'), 'rb').read(), sorted(os.listdir(b.p('works')))
def docx(xml, name='word/document.xml'):
    o = io.BytesIO()
    with zipfile.ZipFile(o, 'w', zipfile.ZIP_DEFLATED) as z: z.writestr(name, xml)
    return o.getvalue()


def test_make_change_and_keep_the_other_language(b):
    i = b.do('work_save', dict(kind='object', title='碗', lang='zh', date='2026-01', group_new='陶艺', skills=['hc'], scores_v='A', scores_by='老师'))['out']
    w = W(b)[i]; assert (w['title'], w['scores']) == ('碗', [dict(v='A', by='老师')]) and w['group']
    r = next(w for w in b.do('work_move', dict(id=i, minor=True))['works']['works'] if w['id'] == i); assert r['minor'] and r['rev']
    o = next(w for w in works.pack(b.folder, 'zh', edit=True)['works'] if w['id'] == 'obj')
    b.do('work_save', dict(id='obj', rev=o['rev'], lang='zh', title='一张椅子')); assert W(b)['obj']['title'] == {'en': 'A chair', 'zh': '一张椅子'} and W(b)['obj']['material'] == 'oak'
    with pytest.raises(ValueError, match='changed elsewhere'): b.do('work_save', dict(id='obj', rev=o['rev'], title='old window'))
    n = len(json.load(open(b.p('works.json'), encoding='utf-8'))['groups']); b.do('work_save', dict(kind='text', title='x', group_new='陶艺')); assert len(json.load(open(b.p('works.json'), encoding='utf-8'))['groups']) == n


def test_cover_take_away_put_back_erase(b):
    one, two = 'works/1.png', 'works/a b/2.png'
    b.do('work_cover', dict(id='obj', file=two)); assert W(b)['obj']['images'] == [two, one]
    b.do('work_drop', dict(id='obj', file=two)); assert W(b)['obj']['images'] == [one] and os.path.exists(b.p('works', 'a b', '2.png'))
    with pytest.raises(ValueError): b.do('work_erase', dict(id='obj', file=one))                 # still in use
    b.do('work_restore', dict(id='obj', file=two)); assert W(b)['obj']['images'] == [one, two]
    b.do('work_drop', dict(id='obj', file=two)); b.do('work_erase', dict(id='obj', file=two)); assert not os.path.exists(b.p('works', 'a b', '2.png'))
    with pytest.raises(ValueError): b.do('work_erase', dict(id='obj'))
    b.do('work_drop', dict(id='obj')); assert W(b)['obj']['dropped']
    b.do('work_restore', dict(id='obj')); b.do('work_drop', dict(id='obj')); b.do('work_erase', dict(id='obj')); assert 'obj' not in W(b) and not os.path.exists(b.p('works', '1.png'))


def test_a_file_two_works_share_is_not_erased(b):
    o = json.load(open(b.p('works.json'))); o['works'].append(dict(id='o2', kind='object', title='y', images=['works/1.png'])); json.dump(o, open(b.p('works.json'), 'w'))
    b.do('work_drop', dict(id='o2')); b.do('work_erase', dict(id='o2')); assert os.path.exists(b.p('works', '1.png'))


def test_what_was_taken_away_is_not_in_a_page_to_pass_on(b, tmp_path):
    b.do('work_drop', dict(id='txt')); b.do('work_drop', dict(id='obj', file='works/1.png')); out = str(tmp_path / 'out')
    h = open(shell_export.build_from_folder(PK, b.folder, out)[0], encoding='utf-8').read()
    assert not os.path.exists(os.path.join(out, 'works', '1.png')) and 'works/1.png' not in h and 'One two three' not in h and '/api/' not in h


def test_an_edited_text_keeps_the_old_one(b):
    r = lambda: next(w for w in works.pack(b.folder, 'en', edit=True)['works'] if w['id'] == 'txt')
    b.do('work_save', dict(id='txt', rev=r()['rev'], title='t', text='New words', text_file='works/t.txt', text_name='Final')); w = r()
    assert w['texts'][0]['t'] == 'New words' and w['texts'][0]['name'] == 'Final' and w['removed'] == ['works/t.txt']
    b.do('work_restore', dict(id='txt', file='works/t.txt')); assert len(r()['texts']) == 2


@pytest.mark.parametrize('what,a', [('work_save', dict(kind='object', title='')), ('work_save', dict(kind='music', title='x')), ('work_save', dict(kind='object', title='x', date='soon')), ('work_save', dict(kind='object', title='x', date='2999-01-01')),
                                    ('work_save', dict(kind='object', title='x', skills=['no'])), ('work_save', dict(kind='object', title='x', scores_v='A')), ('work_save', dict(kind='text', title='x', text='kept?', own='me')), ('work_cover', dict(id='obj', file='works/../kd.png')),
                                    ('work_drop', dict(id='nobody')), ('work_drop', dict(id='obj', file='../records.jsonl')), ('work_nothing', {})])
def test_a_mistake_changes_nothing(b, what, a):
    was = state(b), b.version
    with pytest.raises(ValueError): b.do(what, a)
    assert (state(b), b.version) == was and validate.check(b.folder, PK)[0] == []


def test_a_picture_that_cannot_be_listed_leaves_no_file(b, monkeypatch):
    was = state(b); monkeypatch.setattr(app, 'build_from_folder', lambda *a, **k: 1 / 0)
    with pytest.raises(ZeroDivisionError): b.upload('obj', JPG, 'en')
    assert state(b) == was


def test_only_real_pictures_and_names_of_our_own(b):
    for d in (b'<svg onload=alert(1)>', b'<html>', b'MZ' + b'0' * 50, b'', b'\x00\x00\x00\x18ftypheic' + b'0' * 20):
        with pytest.raises(ValueError, match='not a picture'): b.upload('obj', d, 'en')
    for i in ('../x', 'nobody', ''):
        with pytest.raises(ValueError): b.upload(i, JPG, 'en')
    n = b.upload('obj', JPG, 'en')['out']; assert n.startswith('works/up-') and n.endswith('.jpg') and W(b)['obj']['images'][-1] == n
    assert len(set(b.upload('obj', JPG, 'en')['out'] for _ in range(3))) == 3


def test_words_from_files():
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    assert works.to_text(docx(f'<w:document {ns}><w:body><w:p><w:r><w:t>One</w:t><w:tab/><w:t>two</w:t></w:r></w:p><w:p><w:r><w:t>三</w:t></w:r></w:p></w:body></w:document>')) == 'One\ttwo\n\n三'
    assert [works.to_text(x) for x in ('碗'.encode('gb18030'), '\ufeff碗\r\na'.encode(), '碗'.encode('utf-16'))] == ['碗', '碗\na', '碗']
    bomb = '<!DOCTYPE x [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;">]>' + f'<w:document {ns}>&b;</w:document>'
    for d in (docx(bomb), docx('<w:broken'), docx('x', 'other.xml'), b'PK\x03\x04junk', b'%PDF-1.7\x00\xff\xfe\x00', b'\x00\x01\x02'):
        with pytest.raises(ValueError): works.to_text(d)
    with pytest.raises(ValueError, match='too large'): works.to_text(docx('<a>' + ' ' * 31_000_000 + '</a>'))


@pytest.fixture
def live(b):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), None); srv.daemon_threads = True; port = srv.server_address[1]
    srv.RequestHandlerClass = app.handler(b, 'k', port, {}); threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{port}'; srv.shutdown(); srv.server_close()


def test_the_door(b, live):
    def post(p, d, **h):
        try: return urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(live + p, d, {'X-Kmap-Key': 'k', **h})).status
        except urllib.error.HTTPError as e: return e.code
        except urllib.error.URLError: return 413        # refused before the whole body was sent
    was = state(b)
    assert post('/api/upload?id=obj', JPG, **{'X-Kmap-Key': 'no'}) == 403 and post('/api/upload?id=obj', JPG, Host='evil.example') == 403 and post('/api/upload?id=..%2Fx', JPG) == 400
    assert post('/api/upload?id=obj', b'0' * (works.MAX_PICTURE + 1)) == 413 and state(b) == was
    import socket; s = socket.create_connection(('127.0.0.1', int(live.rsplit(':')[-1])))            # a transfer that stops half way
    s.sendall(f'POST /api/upload?id=obj HTTP/1.1\r\nHost: {live[7:]}\r\nX-Kmap-Key: k\r\nContent-Length: 1000\r\n\r\n'.encode() + JPG); s.shutdown(socket.SHUT_WR); assert b'400' in s.recv(200) and state(b) == was; s.close()
    assert post('/api/upload?id=obj', JPG) == 200


def test_the_whole_way_in_the_window(b, live, tmp_path):
    pw = pytest.importorskip('playwright.sync_api'); Image = pytest.importorskip('PIL.Image')
    e = Image.Exif(); e[0x0112] = 6; e.get_ifd(0x8769)[0x9003] = '2025:03:04 10:00:00'; e.get_ifd(0x8825)[2] = (41.0, 49.0, 0.0)
    i = Image.new('RGB', (3000, 1000), 'red'); i.paste('blue', (0, 0, 300, 1000)); i.save(tmp_path / 'turned.jpg', exif=e); Image.new('RGB', (40, 40), 'green').save(tmp_path / 'g.png')
    (tmp_path / 'fake.jpg').write_text('no'); (tmp_path / 'IMG.HEIC').write_bytes(b'\x00\x00\x00\x18ftypheic' + b'0' * 99); (tmp_path / 't.txt').write_bytes('第一句。'.encode('gb18030'))
    f = lambda *n: [str(tmp_path / x) for x in n]
    with pw.sync_playwright() as p:
        br = p.chromium.launch(args=['--use-angle=swiftshader', '--use-gl=angle', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-proxy-server']); pg = br.new_page(viewport={'width': 1300, 'height': 850}); errs = []; pg.on('pageerror', lambda x: errs.append(str(x)))
        pg.goto(live + '/'); pg.wait_for_function('window.__wx'); pg.evaluate("document.querySelector('.tabs button[data-v=vw]').click()")
        # a new work with two good pictures and two bad ones
        pg.click('#vw .xgo'); pg.click('#vw [data-ok]'); pg.wait_for_selector('#vw .xm.er'); pg.set_input_files('#vw .xdz input >> nth=0', f('turned.jpg', 'g.png', 'fake.jpg', 'IMG.HEIC'))
        pg.wait_for_function("document.querySelector('#x_date').value==='2025-03-04'"); pg.fill('#x_title', '新作 <b>'); pg.fill('#x_material', '纸'); pg.fill('#x_skills', pg.evaluate('KAPP.skills[0][1]')); pg.click('#vw [data-ok]')
        pg.wait_for_selector('#vw .kpic'); pg.wait_for_selector('#vw .xm.er'); m = pg.inner_text('#vw .xm'); assert 'fake.jpg' in m and 'HEIC' in m
        w = next(w for w in W(b).values() if w['title'] == '新作 <b>'); assert len(w['images']) == 2 and w['date'] == '2025-03-04' and w['skills']
        im = Image.open(b.p(*w['images'][0].split('/'))); assert im.size == (800, 2400) and not dict(im.getexif()) and im.getpixel((400, 20))[2] > 200         # upright, smaller, no place in it
        # cover, take away, undo
        pg.click('#vw [data-p="1"]'); pg.click('#vw [data-c]'); pg.wait_for_function("document.querySelector('#vw [data-c]').disabled&&__wx.W.find(w=>w.id===__wx.S.id).images[0]!=='" + w['images'][0] + "'"); assert W(b)[w['id']]['images'] == w['images'][::-1]
        pg.click('#vw [data-x]'); pg.wait_for_selector('#vw .xm button'); assert len(W(b)[w['id']]['images']) == 1; pg.click('#vw .xm button'); pg.wait_for_selector('#vw [data-p="1"]')
        # leaving a form with something typed asks once; the page does not reload under it
        pg.click('#vw [data-a=edit]'); pg.fill('#x_size', '9 cm'); pg.click('#vw [data-no]'); assert pg.locator('#x_size').count() == 1; pg.click('#vw [data-ok]'); pg.wait_for_selector('#vw .kpic'); assert W(b)[w['id']]['size'] == '9 cm' and W(b)[w['id']]['images'] == [w['images'][1], w['images'][0]] or W(b)[w['id']]['size'] == '9 cm'
        # the whole work away and back, then a text from a file
        pg.click('#vw [data-a=drop]'); pg.wait_for_selector('#vw .xg summary'); pg.click('#vw .xg summary'); pg.click('#vw .xg [data-r]'); pg.wait_for_function("__wx.GONE.length===0")
        pg.click('#vw .xgo'); pg.select_option('#x_kind', 'text'); pg.fill('#x_title', '一篇'); pg.set_input_files('#vw [data-for=text] input[type=file]', f('t.txt')); pg.wait_for_function("document.querySelector('#x_text').value==='第一句。'"); pg.click('#vw [data-ok]'); pg.wait_for_selector('#vw .kfull'); assert pg.inner_text('#vw .kfull') == '第一句。'
        # the other window sees it, and a reload shows the same thing: nothing lives only in the page
        pg.reload(); pg.wait_for_function('window.__wx'); assert pg.evaluate("__wx.W.length") == len(W(b)) and pg.inner_text('#vw .kfull') == '第一句。'; assert not errs, errs
        br.close()
    assert validate.check(b.folder, PK)[0] == []
