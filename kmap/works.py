"""The person's finished works: `works.json` in the data folder, pictures and texts in its `works/` folder (docs/DATA.md).

Two kinds only: `object` (it has a physical form: a painting, a model, a garment) and `text` (it has none: a story, a poem, a paper).
A list to look at. Nothing here can change a level; what counts as evidence stays in records.jsonl.
"""
import datetime as dt, hashlib, io, json, os, re, secrets, shutil, xml.etree.ElementTree as ET, zipfile

KINDS, OWN = ('object', 'text'), ('own', 'co', 'ai', '')
PIC = re.compile(r'works/[^\\]+\.(?:jpe?g|png|webp|gif)', re.I)
TXT = re.compile(r'works/[^\\]+\.(?:txt|md)', re.I)
DATE = re.compile(r'\d{4}(?:-(?:0[1-9]|1[0-2])(?:-(?:0[1-9]|[12]\d|3[01]))?)?')
SAID = ('title', 'date_note', 'form', 'material', 'size', 'made_for', 'about', 'note')      # a string, or one per language


def load(folder):
    p = os.path.join(folder, 'works.json')
    if not os.path.exists(p): return dict(groups=[], works=[])
    with open(p, encoding='utf-8') as f: W = json.load(f)
    return dict(W, groups=W.get('groups') or [], works=W.get('works') or [])


def _in(folder, rel, rx):
    """A file under works/, never one outside it."""
    if not isinstance(rel, str) or not rx.fullmatch(rel) or '..' in rel.split('/'): return None
    p = os.path.realpath(os.path.join(folder, *rel.split('/')))
    return p if p.startswith(os.path.realpath(os.path.join(folder, 'works')) + os.sep) and os.path.isfile(p) else None


def picture(folder, rel): return _in(folder, rel, PIC)


def problems(folder, names=None):
    try: W = load(folder)
    except (ValueError, AttributeError) as e: return [f'works.json: {e}']
    P, seen, groups = [], set(), {g.get('id') for g in W['groups']}
    for w in W['works']:
        i = w.get('id'); at = f'works.json: {i}'
        if not i or not re.fullmatch(r'[\w-]+', str(i)): P.append(f'works.json: a work needs an id of letters, digits, - or _: {str(w)[:60]}'); continue
        if i in seen: P.append(f'{at}: the id is used twice')
        seen.add(i)
        if not w.get('title'): P.append(f'{at}: no title')
        if w.get('kind') not in KINDS: P.append(f'{at}: kind must be object or text')
        if w.get('own', '') not in OWN: P.append(f'{at}: own must be own, co, ai or empty (not known)')
        if w.get('date') and not DATE.fullmatch(str(w['date'])): P.append(f'{at}: date must be YYYY, YYYY-MM or YYYY-MM-DD')
        if w.get('group') and w['group'] not in groups: P.append(f"{at}: no group {w['group']}")
        for x in w.get('images') or []:
            if not _in(folder, x, PIC): P.append(f'{at}: no picture {x}')
        for t in w.get('texts') or []:
            if not _in(folder, t.get('file'), TXT): P.append(f"{at}: no text {t.get('file')}")
        for s in w.get('scores') or []:
            if not s.get('v') or not s.get('by'): P.append(f'{at}: a score needs v and by (who gave it)')
        for c in w.get('comments') or []:
            if not c.get('text') or not c.get('by'): P.append(f'{at}: a comment needs text and by')
        if names is not None: P += [f'{at}: not a skill on this map: {s}' for s in w.get('skills') or [] if s not in names]
    return P


def size(t):
    """Words, counting each Chinese or Japanese character as one."""
    return len(re.findall(r'[\u3040-\u30ff\u3400-\u9fff]', t)) + len(re.findall(r"[^\W\d_\u3040-\u30ff\u3400-\u9fff]+(?:['’][^\W\d_]+)?", t))


def rev(w):
    """Changes whenever the entry does, so an old window cannot overwrite a newer edit."""
    return hashlib.sha1(json.dumps(w, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def pack(folder, lang, tree=None, edit=False):
    """What the page needs, in one language; skills get the names they have in this page's tree.
    `edit` is for the desktop app: it adds what was taken away (to put it back) and the ids the form needs. A page made to be passed on never has them."""
    say = lambda x: (x.get(lang) or next(iter(x.values()), '')) if isinstance(x, dict) else (x or '')
    W, name_of = load(folder), {}
    def walk(n):
        if n.get('t') == 'leaf': name_of[n.get('id') or n['n']] = n['n']
        for c in n.get('k') or []: walk(c)
    walk(tree or {})
    out = []
    for w in W['works']:
        if w.get('dropped') and not edit: continue
        o = {k: say(w.get(k)) for k in SAID}
        o.update(id=w['id'], kind=w['kind'], date=str(w.get('date') or ''), own=w.get('own', ''), group=w.get('group', ''), minor=bool(w.get('minor')), images=w.get('images') or [],
                 scores=[dict(v=say(s['v']), by=say(s['by'])) for s in w.get('scores') or []], comments=[dict(text=say(c['text']), by=say(c['by'])) for c in w.get('comments') or []],
                 skills=[name_of.get(s, s) for s in w.get('skills') or []], texts=[])
        for t in w.get('texts') or []:
            with open(_in(folder, t['file'], TXT), encoding='utf-8') as f: b = f.read().strip()
            o['texts'].append(dict(name=say(t.get('name')), t=b, n=size(b), **(dict(file=t['file']) if edit else {})))
        if edit: o.update(rev=rev(w), dropped=w.get('dropped') or '', removed=[x['file'] for x in w.get('removed') or [] if _in(folder, x['file'], PIC) or _in(folder, x['file'], TXT)], sids=w.get('skills') or [])
        out.append(o)
    return dict(groups=[dict(id=g['id'], name=say(g.get('name')), note=say(g.get('note'))) for g in W['groups']], works=out)


def copy_pictures(folder, out_dir):
    for w in load(folder)['works']:
        if w.get('dropped'): continue
        for x in w.get('images') or []:
            to = os.path.join(out_dir, *x.split('/')); os.makedirs(os.path.dirname(to), exist_ok=True); shutil.copy2(_in(folder, x, PIC), to)


# ---- changes made in the desktop app. Nothing is lost by a click: a picture, a text or a work that is taken away stays in the folder until it is erased. ----
SIGN = [(b'\xff\xd8\xff', '.jpg'), (b'\x89PNG\r\n\x1a\n', '.png'), (b'GIF87a', '.gif'), (b'GIF89a', '.gif')]
MAX_PICTURE, MAX_FILE, MAX_PICTURES = 25_000_000, 40_000_000, 80


def write(folder, W):
    p = os.path.join(folder, 'works.json')
    with open(p + '.tmp', 'w', encoding='utf-8') as f: json.dump(W, f, ensure_ascii=False, indent=1)
    os.replace(p + '.tmp', p)


def _find(W, i):
    w = next((w for w in W['works'] if w['id'] == i), None)
    if not w: raise ValueError('no such work')
    return w


def _put(w, k, lang, v):
    """Set one language of a text; the other language keeps what it has."""
    old = w.get(k)
    if isinstance(old, dict):
        if (old.get(lang) or next(iter(old.values()), '')) == v: return
        if v: old[lang] = v
        else: w.pop(k)
    elif v: w[k] = v
    else: w.pop(k, None)


def _new_name(ext): return f"works/up-{dt.date.today():%Y%m%d}-{secrets.token_hex(6)}{ext}"      # never the name the file came with


def _save_file(folder, name, data):
    p = os.path.join(folder, *name.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'xb') as f: f.write(data)


def save(folder, a):
    """Make a work, or change the fields of one."""
    W, lang = load(folder), 'zh' if a.get('lang') == 'zh' else 'en'; s = lambda k, n=300: str(a.get(k) or '').strip()[:n]
    if not s('title'): raise ValueError('a work needs a title')
    if a.get('id'):
        w = _find(W, a['id'])
        if a.get('rev') != rev(w): raise ValueError('changed elsewhere')
    else:
        if a.get('kind') not in KINDS: raise ValueError('kind must be object or text')
        w = dict(id=f'w-{dt.date.today():%Y%m%d}-{secrets.token_hex(4)}', kind=a['kind']); W['works'].append(w)
    for k in SAID:
        if k in a: _put(w, k, lang, s(k, 20000 if k in ('about', 'note') else 300))
    if s('group_new', 80):
        g = next((g for g in W['groups'] if s('group_new', 80) in ((g.get('name') or {}).values() if isinstance(g.get('name'), dict) else [g.get('name')])), None)
        if not g: g = dict(id='g-' + secrets.token_hex(4), name=s('group_new', 80)); W['groups'].append(g)
        w['group'] = g['id']
    elif 'group' in a: w['group'] = s('group'); w['group'] or w.pop('group')
    for k in ('date', 'own'):
        if k in a: w[k] = s(k); w[k] or w.pop(k)
    if w.get('date', '')[:10] > dt.date.today().isoformat(): raise ValueError('the date is in the future')
    if 'minor' in a: w['minor'] = bool(a['minor']); w['minor'] or w.pop('minor')
    if 'skills' in a: w['skills'] = [str(x) for x in a['skills']][:12]
    for k, v in (('scores', 'v'), ('comments', 'text')):        # the form shows the first one; the others stay as they are
        if k + '_v' not in a: continue
        L, val, by = w.get(k) or [], s(k + '_v', 4000), s(k + '_by')
        if not val: L = L[1:]
        else:
            if not by: raise ValueError('say who gave it')
            x = dict(L[0]) if L else {}; _put(x, v, lang, val); _put(x, 'by', lang, by); L = [x] + L[1:]
        w[k] = L; L or w.pop(k)
    if 'text' in a: _set_text(folder, w, a, lang)
    write(folder, W); return w['id']


def _set_text(folder, w, a, lang):
    """The old version of a text is kept with what was taken away."""
    t, f = str(a['text']).replace('\r\n', '\n').strip(), a.get('text_file') or ''
    L = w.setdefault('texts', []); old = next((x for x in L if x['file'] == f), None)
    if f and not old: raise ValueError('no such text')
    if old and 'text_name' in a: _put(old, 'name', lang, str(a['text_name']).strip()[:80])
    if old:
        with open(_in(folder, f, TXT), encoding='utf-8') as g:
            if g.read().strip() == t: return
    if t:
        n = dict(old or {}, file=_new_name('.txt')); old or _put(n, 'name', lang, str(a.get('text_name') or '').strip()[:80])
        _save_file(folder, n['file'], (t + '\n').encode('utf-8'))
        if old: L[L.index(old)] = n
        else: L.append(n)
    elif old: L.remove(old)
    if old: w.setdefault('removed', []).insert(0, old)


def add_picture(folder, i, data):
    """The page has already drawn the picture again as a JPEG (no place, no camera, upright). Here only the bytes decide what it is."""
    ext = '.webp' if data[:4] == b'RIFF' and data[8:12] == b'WEBP' else next((e for b, e in SIGN if data.startswith(b)), None)
    if not ext: raise ValueError('not a picture')
    if len(data) > MAX_PICTURE: raise ValueError('too large')
    W = load(folder); w = _find(W, i); L = w.setdefault('images', [])
    if len(L) >= MAX_PICTURES: raise ValueError('too many pictures')
    n = _new_name(ext); _save_file(folder, n, data); L.append(n); write(folder, W); return n


def cover(folder, i, f):
    W = load(folder); L = _find(W, i).get('images') or []
    if f not in L: raise ValueError('no such picture')
    L.remove(f); L.insert(0, f); write(folder, W)


def move(folder, i, minor):
    W = load(folder); w = _find(W, i); w['minor'] = bool(minor); w['minor'] or w.pop('minor'); write(folder, W)


def drop(folder, i, f=None):
    W = load(folder); w = _find(W, i)
    if not f: w['dropped'] = dt.date.today().isoformat()
    elif f in (w.get('images') or []): w['images'].remove(f); w.setdefault('removed', []).insert(0, dict(file=f))
    else:
        t = next((t for t in w.get('texts') or [] if t['file'] == f), None)
        if not t: raise ValueError('no such file')
        w['texts'].remove(t); w.setdefault('removed', []).insert(0, t)
    write(folder, W)


def restore(folder, i, f=None):
    W = load(folder); w = _find(W, i)
    if not f: w.pop('dropped', None)
    else:
        x = next((x for x in w.get('removed') or [] if x['file'] == f), None)
        if not x: raise ValueError('no such file')
        w['removed'].remove(x)
        if PIC.fullmatch(f): w.setdefault('images', []).append(f)
        else: w.setdefault('texts', []).append(x)
    write(folder, W)


def erase(folder, i, f=None):
    """For good. Only something already taken away can be erased; returns the files to delete once the list is safely written."""
    W = load(folder); w = _find(W, i)
    if f:
        x = next((x for x in w.get('removed') or [] if x['file'] == f), None)
        if not x: raise ValueError('take it away first')
        w['removed'].remove(x); files = [f]
    else:
        if not w.get('dropped'): raise ValueError('take it away first')
        W['works'].remove(w); files = (w.get('images') or []) + [x['file'] for x in (w.get('texts') or []) + (w.get('removed') or [])]
    used = {x for v in W['works'] for x in (v.get('images') or []) + [y['file'] for y in (v.get('texts') or []) + (v.get('removed') or [])]}
    write(folder, W); return [p for p in (_in(folder, x, PIC) or _in(folder, x, TXT) for x in files if x not in used) if p]


def to_text(data):
    """The words in a .docx, .txt or .md file."""
    if data[:4] == b'PK\x03\x04':
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                i = z.getinfo('word/document.xml')
                if i.file_size > 30_000_000: raise ValueError('too large')      # a small zip can unpack to something huge
                with z.open(i) as f: x = f.read(30_000_001)
            if len(x) > 30_000_000: raise ValueError('too large')
            if b'<!DOCTYPE' in x or b'<!ENTITY' in x: raise ValueError('not a text file')
            w = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'; out = []
            for p in ET.fromstring(x).iter(w + 'p'):
                out.append(''.join(e.text or '' if e.tag == w + 't' else '\t' if e.tag == w + 'tab' else '\n' if e.tag in (w + 'br', w + 'cr') else '' for e in p.iter()))
            return '\n\n'.join(out).strip()
        except (KeyError, zipfile.BadZipFile, ET.ParseError, NotImplementedError, RuntimeError, EOFError, OSError): raise ValueError('not a text file')
    codes = ('utf-16',) if data[:2] in (b'\xff\xfe', b'\xfe\xff') else ('utf-8-sig', 'gb18030')
    for c in codes:
        try: t = data.decode(c)
        except UnicodeDecodeError: continue
        if '\0' not in t: return t.replace('\r\n', '\n').replace('\r', '\n').strip()
    raise ValueError('not a text file')
