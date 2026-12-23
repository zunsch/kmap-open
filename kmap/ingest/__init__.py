"""把各种导出文件统一成一种记录格式（records.jsonl，每行一条）：

  {"id": "...", "date": "YYYY-MM-DD", "source": "chatgpt", "kind": "text", "text": "...", "title": "..."}
  {"id": "...", "date": "YYYY-MM-DD", "source": "art", "kind": "image", "path": "...", "title": "...", "status": "finished"}
  {"id": "...", "date": "YYYY-MM-DD", "source": "grades", "kind": "grade", "course": "...", "pct": 92.5, "skills": [...]}

只保留"你自己写的"那一侧（聊天里的用户消息），不保留 AI 的回复。
"""
import json, os, re, glob, hashlib, datetime as dt, csv, zipfile, io

def _id(*parts):
    return hashlib.sha1('|'.join(map(str, parts)).encode()).hexdigest()[:10]

# a short line is kept only when it reports something finished ("Finished the model; both outputs turn.")
_DID = re.compile(r"\b(finished|completed|built|made it|submitted|published|handed in|it works|works now)\b|做完|完成了|写完|画完|交了|发表了|做好了|成功了", re.I)

_CODE = re.compile(r'```.*?(?:```|\Z)', re.S)

def _body(t):
    """Up to 12000 characters are read; of a longer text the opening and the end, where the conclusion is, with a mark
    between them. Code blocks are left out. The hash covers the whole text, so two long notes are never merged."""
    s = _CODE.sub(' ', t).strip()
    return dict(text=s if len(s) <= 12000 else s[:9000] + '\n[...]\n' + s[-3000:], sha=hashlib.sha1(re.sub(r'\s', '', t).encode()).hexdigest())

def _good(t):
    """去掉太短的消息；代码块不算字数，代码外面写的话照样看。"""
    t = _CODE.sub(' ', t or '').strip()
    # Length in "Latin-character units": a CJK character carries about as much as three letters, so a short
    # Chinese report of finished work ("今天做完了模型，两个输出都能转") is kept while "ok thanks" is not.
    if not t:
        return False
    if len(t) + 2 * sum('\u3000' <= ch <= '\u9fff' or '\uac00' <= ch <= '\ud7af' for ch in t) < 40 and not _DID.search(t):
        return False
    return sum(ch in '{}[];=<>$\\' for ch in t) / len(t) < 0.03

def _ts(x):
    if isinstance(x, (int, float)) and x > 0:
        return dt.datetime.fromtimestamp(x, dt.timezone.utc).strftime('%Y-%m-%d')
    return str(x or '')[:10]

_CONV = re.compile(r'(^|/)conversations(-\d+)?\.json$')

def _load_json(path):
    """One conversations.json, or a zip holding conversations.json or split files conversations-000.json, -001, ..."""
    if path.endswith('.zip'):
        z = zipfile.ZipFile(path)
        names = sorted(n for n in z.namelist() if _CONV.search(n))
        if not names:
            raise ValueError('no conversations.json or conversations-NNN.json in ' + path)
        out = []
        for n in names:
            out += json.loads(z.read(n))
        return out
    return json.load(open(path, encoding='utf-8'))

def chatgpt(path):
    """ChatGPT：设置 → 数据控制 → 导出数据。给 zip 或里面的 conversations.json（或分片 conversations-*.json 所在文件夹）。"""
    files = sorted(f for f in glob.glob(os.path.join(path, 'conversations*.json')) if _CONV.search(f.replace(os.sep, '/'))) if os.path.isdir(path) else [path]
    for f in files:
        for c in _load_json(f):
            for nd in (c.get('mapping') or {}).values():
                m = nd.get('message')
                if not m or (m.get('author') or {}).get('role') != 'user':
                    continue
                t = ' '.join(p for p in (m.get('content') or {}).get('parts') or [] if isinstance(p, str)).strip()
                if _good(t):
                    d = _ts(m.get('create_time') or c.get('create_time'))
                    yield dict(id=_id('gpt', c.get('id') or c.get('conversation_id'), m.get('id')), date=d, source='chatgpt', kind='text', **_body(t), title=c.get('title') or '')

def claude(path):
    """Claude：设置 → 隐私 → 导出数据。给 zip 或 conversations.json。"""
    for c in _load_json(path):
        for m in c.get('chat_messages', []):
            if m.get('sender') != 'human':
                continue
            t = (m.get('text') or '').strip()
            if _good(t):
                yield dict(id=_id('claude', c.get('uuid'), m.get('uuid')), date=_ts(m.get('created_at') or c.get('created_at')), source='claude', kind='text', **_body(t), title=c.get('name') or '')

def markdown(path):
    """Obsidian / Notion 导出 / 任何 .md 或 .txt 文件夹。日期取 front matter 的 date，其次是文件名开头的日期（2026-03-01 …），再没有就用文件修改时间。"""
    for f in glob.glob(os.path.join(path, '**', '*.*'), recursive=True):
        if not f.lower().endswith(('.md', '.txt')) or '/.obsidian/' in f.replace('\\', '/'):
            continue
        t = open(f, encoding='utf-8', errors='ignore').read()
        if 'nexus-ai-chat-importer' in t[:400]:   # 已经是聊天导出的副本，跳过，避免重复
            continue
        m = re.search(r'^date:\s*["\']?(\d{4}-\d\d-\d\d)', t, re.M) or re.match(r'(\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01]))(?!\d)', os.path.basename(f))
        d = m.group(1) if m else dt.datetime.fromtimestamp(os.path.getmtime(f)).strftime('%Y-%m-%d')
        body = re.sub(r'^---.*?---', '', t, flags=re.S).strip()
        if _good(body):
            yield dict(id=_id('md', f), date=d, source='notes', kind='text', **_body(body), title=os.path.basename(f))

def art(path):
    """作品照片文件夹。可在同一文件夹放 art.csv（file,date,title,status），status 取 finished / exercise / unfinished / prototype。
    没写日期就读照片 EXIF 拍摄时间，再没有就用文件修改时间。"""
    meta = {}
    p = os.path.join(path, 'art.csv')
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding='utf-8')):
            meta[r['file']] = r
    for f in sorted(glob.glob(os.path.join(path, '**', '*'), recursive=True)):
        if not f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            continue
        r = meta.get(os.path.basename(f), {})
        d = r.get('date') or _exif_date(f) or dt.datetime.fromtimestamp(os.path.getmtime(f)).strftime('%Y-%m-%d')
        yield dict(id=_id('art', f), date=d[:10], source='art', kind='image', path=f, title=r.get('title') or os.path.basename(f), status=(r.get('status') or '').strip() or None)   # unknown until art.csv or the raters say

def _exif_date(f):
    try:
        from PIL import Image
        v = Image.open(f).getexif().get(36867) or Image.open(f).getexif().get(306)
        return v[:10].replace(':', '-') if v else None
    except Exception:
        return None

def grades(path):
    """学校成绩表 CSV：date,course,score,max[,skills,item,level,letter,task]。skills 用分号分隔，写知识地图里的技能名。
    level 是课程级别（比如 "Grade 9"、"Year 1"），成绩轴按它分列、只在同一级别里比较；letter 是成绩单上的字母等级，写了就直接用。
    task 是考核类别（quiz、essay、final…），写了就只和同一类别的比较。
    Canvas、Google Classroom（Google Takeout 里有 Classroom）、成绩单都可以先整理成这个格式。"""
    for r in csv.DictReader(open(path, encoding='utf-8')):
        try:
            pct = float(r['score']) / float(r.get('max') or 100) * 100
        except Exception:
            pct = None
        yield dict(id=_id('grade', r['date'], r['course'], r.get('item', '')), date=r['date'][:10], source='grades', kind='grade',
                   course=r['course'], item=r.get('item', ''), pct=pct, level=(r.get('level') or '').strip(), letter=(r.get('letter') or '').strip(), task=(r.get('task') or '').strip(), skills=[s for s in (r.get('skills') or '').split(';') if s])

ADAPTERS = {'chatgpt': chatgpt, 'claude': claude, 'notes': markdown, 'art': art, 'grades': grades}

def run(inputs, out):
    """inputs: [(adapter, path)]。去重后写 records.jsonl。同一内容出现多次，留日期最早的那条。"""
    kept = {}
    for name, path in inputs:
        for r in ADAPTERS[name](path):
            # same content = same record (an exact re-paste); two notes that only share an opening are kept
            k = r.pop('sha', None) or hashlib.sha1((r.get('path') or r['id']).encode()).hexdigest()
            if r['kind'] == 'text': r['sha'] = k[:12]
            if k not in kept: kept[k] = r
            elif r['date'] and r['date'] < kept[k]['date']: kept[k] = r
    with open(out, 'w', encoding='utf-8') as fo:
        for r in kept.values(): fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    return len(kept)
