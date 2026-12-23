"""kmap as a program on your own computer: `python -m kmap app --data mydata`.

It opens the map in its own window, saves what you write there into the data folder, and works the levels and the page
out again each time. It needs only Python: no account, no AI, no internet. Nothing leaves the computer; the window talks
to this program over 127.0.0.1, and a request must carry the key made for this run.
"""
import datetime as dt, hashlib, http.server, json, os, re, secrets, shutil, socket, subprocess, sys, tempfile, threading, time, urllib.parse, urllib.request, webbrowser
from . import guide, levels, validate, views, works
from .shell_export import build_from_folder

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 47321                   # fixed, so a second start finds the first one
SAVED = ('records.jsonl', 'goals.json', 'corrections.jsonl', 'state.json', 'works.json')
VENDOR = [(re.compile(r'https://cdnjs\.cloudflare\.com/ajax/libs/(?:d3|three\.js)/[^/]+/([\w.]+\.js)'), r'/vendor/\1'),
          (re.compile(r'https://cdn\.jsdelivr\.net/npm/three@[\d.]+/examples/js/\w+/(\w+\.js)'), r'/vendor/\1'),
          (re.compile(r'<link rel="stylesheet" href="https://cdn\.jsdelivr\.net/npm/@fontsource[^"]*">'), '')]
FONTS = ("<style>@font-face{font-family:'Inter Variable';font-weight:100 900;src:url(/vendor/inter-latin-wght-normal.woff2)}"
         + ''.join(f"@font-face{{font-family:'Barlow Semi Condensed';font-weight:{w};src:url(/vendor/barlow-semi-condensed-latin-{w}-normal.woff2)}}" for w in (400, 500, 600, 700)) + '</style>')
MIME = {'.svg': 'image/svg+xml', '.js': 'text/javascript', '.woff2': 'font/woff2', '.html': 'text/html; charset=utf-8', '.txt': 'text/plain; charset=utf-8'}

PICS = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.gif': 'image/gif'}


def rd(p, default):
    if not os.path.exists(p): return default
    with open(p, encoding='utf-8') as f: return json.load(f)


def wr(p, o):
    """Write beside the file, then swap: a crash never leaves half a file."""
    with open(p + '.tmp', 'w', encoding='utf-8') as f: json.dump(o, f, ensure_ascii=False, indent=1)
    os.replace(p + '.tmp', p)


def add_line(p, o):
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    with open(p + '.tmp', 'w', encoding='utf-8') as f: f.write(old + ('' if not old or old.endswith('\n') else '\n') + json.dumps(o, ensure_ascii=False) + '\n')
    os.replace(p + '.tmp', p)


class Book:
    """The data folder and the page made from it."""
    def __init__(self, folder):
        self.folder, self.site, self.lock = os.path.abspath(folder), tempfile.mkdtemp(prefix='kmap_site_'), threading.RLock()
        if not any(os.path.exists(os.path.join(self.folder, l, 'kd.json')) for l in ('zh', 'en')): raise ValueError(f'{folder}: no data folder (docs/DATA.md) here')
        self.stamp, self.version = None, 0
        self.build()

    def p(self, *a): return os.path.join(self.folder, *a)

    def _stamp(self):
        """Only the files a person or an AI writes; the views are made from them."""
        fs = ['records.jsonl', 'ratings.json', 'standards.json', 'corrections.jsonl', 'goals.json', 'threads.json', 'traits.json', 'refs.json', 'texts.json', 'bench.json', 'works.json']
        return [(f, os.stat(self.p(f)).st_mtime_ns, os.stat(self.p(f)).st_size) for f in fs if os.path.exists(self.p(f))]

    def build(self):
        with self.lock:
            if os.path.exists(self.p('records.jsonl')):
                levels.advance(self.folder)
                if levels.hand_made(self.folder):
                    un = levels.apply(self.folder)
                    if un: raise ValueError('not a skill on this map: ' + ', '.join(un[:3]))
                else: views.build(self.folder)
            P, _ = validate.check(self.folder, HERE)
            if P: raise ValueError('; '.join(P[:3]))
            build_from_folder(HERE, self.folder, self.site, pictures=False)
            self.stamp = self._stamp(); self.version += 1

    def fresh(self):
        """Rebuild when a file was changed outside the window (by an editor or an AI)."""
        with self.lock:
            if self._stamp() != self.stamp: self.build()

    def change(self, do):
        """Run one change. If the map cannot be made from the result, everything goes back to how it was."""
        with self.lock:
            keep = tempfile.mkdtemp(prefix='kmap_keep_')
            try:
                had = [f for f in os.listdir(self.folder) if f.endswith(('.json', '.jsonl')) or f in ('zh', 'en')]
                for f in had: (shutil.copytree if os.path.isdir(self.p(f)) else shutil.copy2)(self.p(f), os.path.join(keep, f))
                try: do(); self.build()
                except Exception:
                    for f in SAVED:
                        if f not in had and os.path.exists(self.p(f)): os.remove(self.p(f))
                    for f in had:
                        if os.path.isdir(self.p(f)): shutil.copytree(os.path.join(keep, f), self.p(f), dirs_exist_ok=True)
                        else: shutil.copy2(os.path.join(keep, f), self.p(f))
                    self.stamp = self._stamp()
                    raise
                self.remember([os.path.join(keep, f) for f in SAVED])
            finally: shutil.rmtree(keep, ignore_errors=True)

    def remember(self, paths):
        h = self.p('history', dt.datetime.now().strftime('%Y%m%d-%H%M%S-%f')); os.makedirs(h)
        for f in paths:
            if os.path.exists(f): shutil.copy2(f, h)
        for old in sorted(os.listdir(self.p('history')))[:-200]: shutil.rmtree(self.p('history', old), ignore_errors=True)

    def change_works(self, do, lang):
        """A change of the works list. It cannot move a level, so only the page is made again. All or nothing, like `change`."""
        with self.lock:
            if self._stamp() != self.stamp: self.build()        # something else was edited outside the window: take that in first
            p, d = self.p('works.json'), self.p('works'); old = open(p, 'rb').read() if os.path.exists(p) else None
            had = set(os.listdir(d)) if os.path.isdir(d) else set()
            try:
                out = do()
                K = [rd(self.p(l, 'kd.json'), None) for l in ('zh', 'en')]
                P = works.problems(self.folder, {n.get('id') or n['n'] for k in K if k for n, _ in levels._leaves_in_order(k['tree'])})
                if P: raise ValueError('; '.join(P[:3]).replace('works.json: ', ''))
                build_from_folder(HERE, self.folder, self.site, pictures=False)
            except Exception:
                if old is None:
                    if os.path.exists(p): os.remove(p)
                else:
                    with open(p + '.tmp', 'wb') as f: f.write(old)
                    os.replace(p + '.tmp', p)
                for f in (set(os.listdir(d)) if os.path.isdir(d) else set()) - had:        # what this change had put there
                    if f.startswith('up-'): os.remove(os.path.join(d, f))
                self.stamp = self._stamp()
                raise
            if old is not None:
                t = os.path.join(tempfile.mkdtemp(prefix='kmap_keep_'), 'works.json')
                with open(t, 'wb') as f: f.write(old)
                self.remember([t]); shutil.rmtree(os.path.dirname(t), ignore_errors=True)
            self.stamp = self._stamp(); self.version += 1
            l = lang if os.path.exists(self.p(lang, 'kd.json')) else next(l for l in ('zh', 'en') if os.path.exists(self.p(l, 'kd.json')))
            return dict(version=self.version, out=out, works=works.pack(self.folder, l, rd(self.p(l, 'kd.json'), {})['tree'], edit=True))

    def upload(self, i, data, lang):
        if not re.fullmatch(r'[\w-]+', i): raise ValueError('no such work')
        return self.change_works(lambda: works.add_picture(self.folder, i, data), lang)

    # ---- what the window can do ----
    def goals(self): return rd(self.p('goals.json'), dict(goals=[]))

    def goal(self, G, i):
        g = next((g for g in G.get('goals', []) if g['id'] == i), None)
        if not g: raise ValueError('no such goal')
        return g

    def do(self, what, a):
        today = dt.date.today().isoformat(); s = lambda k, n=4000: str(a.get(k) or '').strip()[:n]
        if what == 'state':          # self ratings, ticked boxes and view choices: kept, but they are not evidence
            if not re.fullmatch(r'km_\w{1,30}', s('key', 40)) or len(json.dumps(a.get('value'))) > 200000: raise ValueError('bad setting')
            with self.lock: S = rd(self.p('state.json'), {}); S[a['key']] = a.get('value'); wr(self.p('state.json'), S)
            return {}
        if what.startswith('work_'):
            i, f, lang, d = s('id'), s('file') or None, 'zh' if a.get('lang') == 'zh' else 'en', self.folder; gone = []
            do = {'work_save': lambda: works.save(d, a), 'work_cover': lambda: works.cover(d, i, f), 'work_move': lambda: works.move(d, i, a.get('minor')), 'work_drop': lambda: works.drop(d, i, f),
                  'work_restore': lambda: works.restore(d, i, f), 'work_erase': lambda: gone.extend(works.erase(d, i, f))}.get(what)
            if not do: raise ValueError('unknown request')
            r = self.change_works(do, lang)
            for p in gone:
                try: os.remove(p)
                except OSError: pass        # open in another program: nothing points to it any more
            return r
        if what == 'goal':
            def f(): G = self.goals(); self.goal(G, s('id')); G['current'] = s('id'); wr(self.p('goals.json'), G)
        elif what == 'choose':
            if not s('why'): raise ValueError('say why you choose it')
            def f():
                G = self.goals(); g = self.goal(G, s('id'))
                g['chosen'], g['chosen_why'] = s('option'), s('why'); G['current'] = g['id']; wr(self.p('goals.json'), G)
        elif what == 'try':
            t = {k: s(k) for k in ('date', 'result', 'done', 'worked', 'worth', 'note', 'changed', 'new', 'self_view', 'option') if s(k)}
            t.setdefault('date', today)
            def f(): G = self.goals(); self.goal(G, s('id')).setdefault('tried', []).append(t); wr(self.p('goals.json'), G)
        elif what == 'record':
            if not s('title') or not a.get('skills'): raise ValueError('a record needs a title and at least one skill')
            r = dict(id='app-' + dt.datetime.now().strftime('%Y%m%d%H%M%S') + '-' + secrets.token_hex(2), date=s('date') or today, logged=today, title=s('title', 200), excerpt=s('text') or s('title', 200),
                     type=s('type'), own=s('own'), register='careful' if a.get('careful') else 'casual', skills=[str(x) for x in a['skills']][:12], source='app')
            if a.get('image'): r['kind'] = 'image'
            if s('by'): r['outside'] = dict(kind='comment', by=s('by', 200), verdict=s('verdict'), **(dict(stage=s('stage')) if s('stage') else {}))
            if r['date'] > today: raise ValueError('the date is in the future')
            def f(): add_line(self.p('records.jsonl'), r)
        elif what == 'correct':
            if not s('why'): raise ValueError('say why')
            w = {'out': True, 'back': False}.get(s('how'))
            sets = {k: s(k) for k in ('own', 'date') if s(k)} or None
            if w is None and not sets: raise ValueError('nothing to correct')
            def f(): levels.correct(self.folder, s('id'), today, s('why'), sets, w)
        else: raise ValueError('unknown request')
        self.change(f)
        return dict(version=self.version)

    def records(self):
        out = levels.corrections(self.folder); gone = {}
        for c in out:
            if 'withdraw' in c: gone[c['id']] = bool(c['withdraw'])
        R = []
        if os.path.exists(self.p('records.jsonl')):
            with open(self.p('records.jsonl'), encoding='utf-8') as f:
                for ln in f:
                    if ln.strip():
                        r = json.loads(ln); R.append(dict(id=r['id'], date=r['date'][:10], own=r['own'], out=gone.get(r['id'], False), zh='' if r.get('private') else guide._tr(r.get('title_zh') or r.get('title') or r.get('excerpt') or '', 'zh')[:90],
                                                          en='' if r.get('private') else guide._tr(r.get('title_en') or r.get('title') or r.get('excerpt') or '', 'en')[:90]))
        return sorted(R, key=lambda r: r['date'], reverse=True)

    def page(self, name, key):
        """The same page as `kmap page`, with local copies of the libraries and the panel for writing."""
        with open(os.path.join(self.site, name), encoding='utf-8') as f: h = f.read()
        for a, b in VENDOR: h = a.sub(b, h)
        j = lambda o: json.dumps(o, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
        js = ''
        for n in ('app.js', 'workedit.js'):
            with open(os.path.join(HERE, 'shell', n), encoding='utf-8') as f: js += f.read() + '\n'
        have = [l for l in ('zh', 'en') if os.path.exists(self.p(l, 'kd.json'))]; lang = name.split('.')[1] if name.count('.') == 2 else have[0]
        ref = levels._ref_lang(self.folder, levels.load(self.folder)[0]) if os.path.exists(self.p('records.jsonl')) else lang
        pair = levels._pairing(self.folder, ref, lang); K = {l: rd(self.p(l, 'kd.json'), None) for l in {ref, lang}}
        a, b = ([n for n, _ in levels._leaves_in_order(K[l]['tree'])] for l in (ref, lang))
        skills = [[a[i].get('id') or a[i]['n'], b[x]['n']] for i, x in pair.items() if x is not None]
        info = j(dict(key=key, version=self.version, state=rd(self.p('state.json'), {}), skills=skills, lang=lang, t=rd(os.path.join(HERE, 'shell', f'app.{lang}.json'), {})))
        boot = f'<script>window.KAPP={info};try{{for(const k in KAPP.state)localStorage.setItem(k,typeof KAPP.state[k]==="string"?KAPP.state[k]:JSON.stringify(KAPP.state[k]))}}catch(e){{}}</script>'
        h = h.replace('<head>', '<head><meta name="google" content="notranslate"><link rel="icon" href="/vendor/icon.svg">' + FONTS + boot, 1).replace('<html ', '<html translate="no" ', 1) if '<head>' in h else FONTS + boot + h
        i = h.rfind('</body>'); js = '<script>' + js + '</script>'
        return h[:i] + js + h[i:] if i >= 0 else h + js


def handler(book, key, port, life):
    hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def out(self, code, body, kind='application/json'):
            b = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)).encode('utf-8')
            self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store'); self.send_header('X-Content-Type-Options', 'nosniff'); self.send_header('X-Frame-Options', 'DENY'); self.send_header('Referrer-Policy', 'no-referrer')
            self.end_headers(); self.wfile.write(b)

        def ok(self):          # another site must not be able to reach this program through the browser
            return self.headers.get('Host') in hosts and self.headers.get('X-Kmap-Key') == key

        def do_GET(self):
            path = self.path.split('?')[0]
            if self.headers.get('Host') not in hosts: return self.out(403, {'error': 'host'})
            if path == '/hello': return self.out(200, {'kmap': 1, 'build': life.get('build'), 'data': life.get('data')})
            if path in ('/', '/index.html', '/index.en.html', '/index.zh.html'):
                n = path.strip('/') or 'index.html'
                try: book.fresh(); err = None
                except Exception as e: err = e
                if not os.path.exists(os.path.join(book.site, n)): return self.out(404, 'not found', MIME['.txt'])
                life['seen'] = 0; life['open'] = True
                h = book.page(n, key)
                if err: h = h.replace('window.KAPP={', 'window.KAPPERR=' + json.dumps(str(err)).replace('<', '\\u003c') + ';window.KAPP={', 1)
                return self.out(200, h, MIME['.html'])
            m = re.fullmatch(r'/vendor/([\w.-]+)', path)
            if m and os.path.isfile(os.path.join(HERE, 'vendor', m.group(1))):
                with open(os.path.join(HERE, 'vendor', m.group(1)), 'rb') as f: return self.out(200, f.read(), MIME.get(os.path.splitext(m.group(1))[1], 'application/octet-stream'))
            if path.startswith('/works/') and self.headers.get('Sec-Fetch-Site', 'same-origin') == 'same-origin':      # a picture cannot carry the key, so another site is told apart by this
                p = works.picture(book.folder, urllib.parse.unquote(path[1:]))
                if p:
                    with open(p, 'rb') as f: return self.out(200, f.read(), PICS[os.path.splitext(p)[1].lower()])
            if path == '/api/ping' and self.ok(): life['seen'] = 0; return self.out(200, {'version': book.version, 'changed': book._stamp() != book.stamp})
            if path == '/api/records' and self.ok(): return self.out(200, book.records())
            return self.out(404, {'error': 'not found'})

        def do_POST(self):
            if not self.ok(): return self.out(403, {'error': 'key'})
            path, _, q = self.path.partition('?'); q = dict(urllib.parse.parse_qsl(q)); what = path.replace('/api/', '', 1)
            try: n = int(self.headers.get('Content-Length') or -1)
            except ValueError: n = -1
            top = {'upload': works.MAX_PICTURE, 'totext': works.MAX_FILE}.get(what, 4000000)
            if n < 0 or n > top:
                self.close_connection = True        # the rest of the body is not read
                return self.out(411 if n < 0 else 413, {'error': 'too large' if n > top else 'length'})
            self.connection.settimeout(60)
            try: b = self.rfile.read(n)
            except OSError: b = b''
            if len(b) != n: self.close_connection = True; return self.out(400, {'error': 'cut off'})
            try:
                if what == 'upload': return self.out(200, book.upload(q.get('id', ''), b, 'zh' if q.get('lang') == 'zh' else 'en'))
                if what == 'totext': return self.out(200, {'text': works.to_text(b)})
                return self.out(200, book.do(what, json.loads(b or b'{}')))
            except (ValueError, KeyError, TypeError, AttributeError) as e: return self.out(400, {'error': str(e)})
            except OSError as e: return self.out(500, {'error': 'disk: ' + (e.strerror or str(e))})
    return H


def open_window(url):
    """A window of its own when Edge or Chrome is there, otherwise the usual browser."""
    env = os.environ.get
    tries = [os.path.join(env(v) or '', *p) for v in ('PROGRAMFILES(X86)', 'PROGRAMFILES', 'LOCALAPPDATA') if env(v) for p in (('Microsoft', 'Edge', 'Application', 'msedge.exe'), ('Google', 'Chrome', 'Application', 'chrome.exe'))]
    tries += ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'] + [x for x in map(shutil.which, ('google-chrome', 'chromium', 'microsoft-edge')) if x]
    for b in tries:
        if os.path.isfile(b):
            try: subprocess.Popen([b, '--app=' + url, '--window-size=1600,1000', '--disable-features=Translate'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return
            except OSError: pass
    webbrowser.open(url)


def build():
    """What is installed now: changes when the program files are replaced."""
    return max(int(os.path.getmtime(p)) for p in (os.path.join(HERE, 'app.py'), os.path.join(HERE, 'levels.py'), os.path.join(HERE, 'shell', 'app.js'), os.path.join(HERE, 'shell', 'path.js'), os.path.join(HERE, 'shell', 'works.js'), os.path.join(HERE, 'shell', 'workedit.js')))


def hello(port):
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f'http://127.0.0.1:{port}/hello', timeout=1) as r: return json.load(r)
    except Exception: return None


def running(port):
    h = hello(port); return 0 if h is None else h.get('build') or -1


def mark(folder):
    """Tells two data folders apart without saying where they are."""
    return hashlib.sha256(os.path.normcase(os.path.realpath(folder)).encode('utf-8')).hexdigest()[:16]


def serve(folder, port=PORT, window=True):
    """Start, open the window, and stop about three minutes after the last window is closed."""
    now_, tries, me = build(), 0, mark(folder)
    for port in range(port, port + 10):        # another map may be open: this one then gets the next port
        h = hello(port)
        if h is None or h.get('data') in (None, me): break
    while running(port) not in (0, now_) and tries < 40: time.sleep(.3); tries += 1       # an older copy stops by itself after an update
    if running(port):
        if window: open_window(f'http://127.0.0.1:{port}/')
        return None
    book, key, life = Book(folder), secrets.token_urlsafe(24), dict(seen=0, open=False, build=now_, data=me)
    http.server.ThreadingHTTPServer.allow_reuse_address = os.name != 'nt'       # on Windows it would let two programs share the port
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), handler(book, key, port, life)); srv.daemon_threads = True

    def watch():       # counts its own steps, not the clock, so a computer that slept is not taken for a closed window
        while life['seen'] < (36 if life['open'] else 120) and build() == now_: time.sleep(5); life['seen'] += 1
        srv.shutdown()
    threading.Thread(target=watch, daemon=True).start()
    if window: open_window(f'http://127.0.0.1:{port}/')
    try: srv.serve_forever()
    finally: srv.server_close(); shutil.rmtree(book.site, ignore_errors=True)
    return book
