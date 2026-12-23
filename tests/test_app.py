"""The desktop app: what the window can do, what it refuses, and that a mistake never damages the data."""
import json, os, shutil, threading, time, urllib.error, urllib.request
import pytest
from kmap import app, launch, levels as L
from test_guide import folder, rec

OPEN = urllib.request.build_opener(urllib.request.ProxyHandler({})).open


@pytest.fixture
def book(tmp_path):
    g = dict(id='g', name='Pots', needs=[dict(skill='Fine arts', level='B')], options=[dict(id='a', do='x', good='y', bad='z'), dict(id='b', do='x', good='y', bad='z')])
    f = folder(tmp_path, [rec('a', '2026-01-01')], goals=dict(goals=[g])); L.apply(f)
    b = app.Book(f); yield b
    shutil.rmtree(b.site, ignore_errors=True)


def lines(b, f): return [json.loads(x) for x in open(b.p(f), encoding='utf-8') if x.strip()]
def files(b): return {f: open(b.p(f), 'rb').read() for f in app.SAVED + ('en/kd.json',) if os.path.exists(b.p(f))}


def test_a_new_record_is_on_the_map_even_after_the_old_last_day(book):
    book.do('record', dict(title='碗', skills=['Handicrafts'], type='do', own='own', careful=True))
    K = json.load(open(book.p('en', 'kd.json'))); n = [n for n, _ in L._leaves_in_order(K['tree']) if n['n'] == 'Handicrafts'][0]
    assert n['g'] == 'D' and K['tnow'] == lines(book, 'records.jsonl')[-1]['date'] and L.verify(book.folder) == []
    assert os.listdir(book.p('history'))


@pytest.mark.parametrize('what,a', [('record', dict(title='x', skills=['no such skill'], type='do', own='own')), ('record', dict(title='x', skills=['Handicrafts'], type='nonsense', own='own')),
                                    ('record', dict(title='x', skills=['Handicrafts'], type='do', own='own', date='2999-01-01')), ('try', dict(id='g', result='nonsense')), ('choose', dict(id='g', option='zz', why='w')),
                                    ('correct', dict(id='nobody', how='out', why='w')), ('goal', dict(id='zz')), ('state', dict(key='../x', value=1)), ('nothing', {})])
def test_a_mistake_changes_nothing(book, what, a):
    was = files(book)
    with pytest.raises(ValueError): book.do(what, a)
    assert files(book) == was and L.verify(book.folder) == []


def test_choose_try_and_correct(book):
    book.do('choose', dict(id='g', option='a', why='near')); book.do('try', dict(id='g', option='a', done='yes', result='opposite', worked='no'))
    g = json.load(open(book.p('en', 'kd.json')))['now']['goals'][0]; assert g['act'] == 'switch' and g['ops'][0]['failed']
    book.do('correct', dict(id='a', how='out', why='not mine')); assert book.records()[0]['out'] and lines(book, 'records.jsonl')[0]['id'] == 'a'
    book.do('correct', dict(id='a', how='back', why='it is')); assert not book.records()[0]['out']


def test_a_file_changed_by_an_editor_is_picked_up_and_a_broken_one_is_reported(book):
    v = book.version; app.add_line(book.p('records.jsonl'), rec('b', '2026-01-02')); book.fresh(); assert book.version == v + 1
    open(book.p('records.jsonl'), 'a').write('{broken'); page = open(os.path.join(book.site, 'index.html')).read()
    with pytest.raises(ValueError): book.fresh()
    assert open(os.path.join(book.site, 'index.html')).read() == page


def test_only_this_window_may_talk_to_it(tmp_path, monkeypatch):
    f = folder(tmp_path, [rec('a', '2026-01-01', title='</script><script>alert(1)</script>')]); L.apply(f); port = 47399
    t = threading.Thread(target=app.serve, args=(f, port, False), daemon=True); t.start()
    for _ in range(100):
        if app.running(port): break
        time.sleep(.1)
    u = f'http://127.0.0.1:{port}'
    def code(path, data=None, **h):
        try: return OPEN(urllib.request.Request(u + path, data, {k.replace('_', '-'): v for k, v in h.items()})).status
        except urllib.error.HTTPError as e: return e.code
    h = OPEN(u + '/').read().decode(); key = h.split('"key": "')[1].split('"')[0]
    assert 'cdn.jsdelivr' not in h and 'cdnjs' not in h and '<script>alert(1)' not in h and 'KAPP' in h
    assert code('/', Host='evil.example') == 403 and code('/api/records') == 404 and code('/api/goal', b'{}') == 403 and code('/api/goal', b'{}', X_Kmap_Key='wrong') == 403
    assert code('/api/records', X_Kmap_Key=key) == 200 and code('/api/state', b'{"key":"km_a","value":1}', X_Kmap_Key=key) == 200
    assert code('/vendor/three.min.js') == 200 and code('/vendor/..%2Fapp.py') == 404 and code('/vendor/../app.py') == 404
    assert all(os.path.exists(os.path.join(app.HERE, 'vendor', x)) for x in __import__('re').findall(r'/vendor/([\w.-]+)', h))
    assert app.serve(f, port, False) is None          # a second start finds the first


def test_the_launcher_finds_or_asks_and_remembers(tmp_path, monkeypatch):
    monkeypatch.setattr(launch, 'REMEMBER', str(tmp_path / 'r.json')); (tmp_path / 'd').mkdir(); (tmp_path / 'root').mkdir()
    d = folder(tmp_path / 'd', [rec('a', '2026-01-01')])
    assert launch.find(str(tmp_path / 'root'), lambda: '') is None and launch.find(str(tmp_path / 'root'), lambda: d) == d
    assert launch.find(str(tmp_path / 'root'), lambda: pytest.fail('asked again')) == d


# ---------- hand-written summaries follow the levels (kmap/refresh.py) ----------
def test_sentences_and_lists_follow_a_correction(tmp_path):
    from kmap import refresh
    f = folder(tmp_path, [rec('a', '2026-01-01')]); L.apply(f); K = json.load(open(os.path.join(f, 'en', 'kd.json'))); X = [n for n, _ in L._leaves_in_order(K['tree'])]
    K.update(id=dict(level=dict(rule='r'), attrs=[], **{'class': dict(main='Potter', mainWhy='')}, idn=[['Lv 1', ''], ['Potter', '']]), dir=[dict(n='d', keys=[['Fine arts', 'S']], fa=3)], dsum='')
    X[0]['g'] = 'B'; T = dict(en={'id.class.mainWhy': f"now {{level:{X[0]['n']}}}", 'dsum': '{dir1} {fit1}'})
    refresh.refresh(K, 'en', T); assert K['id']['class']['mainWhy'] == 'now B' == K['id']['idn'][1][1] and K['dir'][0]['keys'][0][1] != 'S' and K['dsum'].startswith('d ') and K['id']['level']['dist']['B'] == 1
    with pytest.raises(ValueError, match='texts.json'): refresh.refresh(K, 'en', dict(en={'dsum': '{level:nobody}'}))


def test_a_late_record_is_never_left_out_in_silence(tmp_path):
    f = folder(tmp_path, [rec('a', '2026-01-01')]); L.apply(f)
    with open(os.path.join(f, 'records.jsonl'), 'a', encoding='utf-8') as h: h.write('\n' + json.dumps(rec('b', '2026-08-01')))
    assert any('not counted' in p for p in L.verify(f))
    L.advance(f); L.apply(f); assert not any('not counted' in p for p in L.verify(f))


def test_every_file_reads_on_the_oldest_supported_python():
    """An f-string that reuses its own quotes is a syntax error before 3.12, and then nothing opens.."""
    import ast, glob, sys, tokenize
    root = os.path.dirname(app.HERE)
    for p in glob.glob(os.path.join(root, '**', '*.py*'), recursive=True):
        if not p.endswith(('.py', '.pyw')): continue
        src = open(p, encoding='utf-8').read(); ast.parse(src, feature_version=(3, 10))
        if sys.version_info < (3, 12): continue
        stack = []
        with open(p, 'rb') as h:
            for t in tokenize.tokenize(h.readline):
                k = tokenize.tok_name[t.type]
                if k == 'FSTRING_START': stack.append(t.string.lstrip('fFrRbB'))
                elif k == 'FSTRING_END': stack.pop()
                elif stack and k == 'STRING': assert not t.string.lstrip('rRbBuU').startswith(stack[-1][0]) or len(stack[-1]) == 3, (p, t.start)


def test_after_an_update_the_old_copy_makes_way(tmp_path, monkeypatch):
    f = folder(tmp_path, [rec('a', '2026-01-01')]); L.apply(f); port = 47398; v = [1]
    monkeypatch.setattr(app, 'build', lambda: v[0]); real = time.sleep; monkeypatch.setattr(app.time, 'sleep', lambda s: real(min(s, .05)))
    a = threading.Thread(target=app.serve, args=(f, port, False), daemon=True); a.start()
    for _ in range(100):
        if app.running(port): break
        real(.05)
    assert app.running(port) == 1
    v[0] = 2; b = threading.Thread(target=app.serve, args=(f, port, False), daemon=True); b.start()
    for _ in range(100):
        if app.running(port) == 2: break
        real(.05)
    assert app.running(port) == 2 and not a.is_alive()


def test_two_maps_can_be_open_at_once(tmp_path):
    fs = []
    for n in 'ab': (tmp_path / n).mkdir(); f = folder(tmp_path / n, [rec(n, '2026-01-01')]); L.apply(f); fs.append(f)
    def wait(p):
        for _ in range(100):
            if app.running(p): return True
            time.sleep(.1)
    threading.Thread(target=app.serve, args=(fs[0], 47430, False), daemon=True).start(); assert wait(47430)
    assert app.serve(fs[0], 47430, False) is None                                  # the same map: the open one is used
    threading.Thread(target=app.serve, args=(fs[1], 47430, False), daemon=True).start(); assert wait(47431)      # another map: its own window
    assert app.hello(47430)['data'] == app.mark(fs[0]) and app.hello(47431)['data'] == app.mark(fs[1]) and str(tmp_path) not in json.dumps(app.hello(47431))
    assert app.serve(fs[1], 47430, False) is None and app.running(47432) == 0
