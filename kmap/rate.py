"""第 2 到 4 步：对应技能、多评分者盲评、合并。"""
import hashlib, json, os, collections, itertools, mimetypes
from .vote import vote
from .prompts import LABEL, MAP, ART

def _batches(xs, n):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]

def _block(rs, maxlen=1500):
    return ''.join(f"=={r['id']}\n{(r.get('text') or r.get('title') or '')[:maxlen]}\n" for r in rs)

def _cache(path):
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}

def _h(*parts):
    h = hashlib.sha1()
    for p in parts: h.update(p if isinstance(p, bytes) else str(p).encode()); h.update(b'|')
    return h.hexdigest()[:12]

def _ck(r, *how):
    """Cache key: the record id plus a hash of its content (the image itself for a photo) and of how it is judged
    (prompt, model, skill list), so a changed record or a changed question is asked again and nothing else is."""
    if r.get('kind') == 'image' and os.path.exists(r.get('path') or ''): body = open(r['path'], 'rb').read()
    else: body = r.get('text') or r.get('title') or r.get('path') or ''
    return r['id'] + ':' + _h(body, *how)

def map_skills(records, leaves, rater, out, batch=40):
    """每条记录对应到知识地图的技能。成绩记录自带 skills 的不用模型。缓存按内容，内容变了就重新对应。"""
    done = _cache(out)
    sk = '\n'.join('- ' + s for s in leaves)
    keys = {r['id']: _ck(r, MAP, getattr(rater, 'name', '') or '', sk) for r in records if r['kind'] != 'grade'} if rater else {}
    if not rater:      # reading back a finished mapping
        last = {k.split(':')[0]: v for k, v in done.items()}
        return {r['id']: (r.get('skills', []) if r['kind'] == 'grade' else last.get(r['id'], [])) for r in records}
    todo = [r for r in records if r['kind'] != 'grade' and keys[r['id']] not in done]
    for b in _batches(todo, batch):
        res = rater.ask(MAP.replace('{skills}', sk) + _block(b, 600))
        for r in b:
            done[keys[r['id']]] = [s for s in (res.get(r['id'], {}) or {}).get('skills', []) if s in leaves]
        json.dump(done, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(done, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    return {r['id']: (r.get('skills', []) if r['kind'] == 'grade' else done.get(keys[r['id']], [])) for r in records}

def label(records, raters, outdir, batch=40):
    """每个评分者独立评一遍文字（语域 + 是否本人 + 类型 + 量表分）和作品（AP 分 + 状态）。结果缓存，断了可以接着跑。"""
    os.makedirs(outdir, exist_ok=True)
    texts = [r for r in records if r['kind'] == 'text']
    imgs = [r for r in records if r['kind'] == 'image']
    for rt in raters:
        p = os.path.join(outdir, rt.name.replace(':', '_').replace('/', '_') + '.json')
        done = _cache(p)
        hk = p + '.content'      # id -> content key it was labelled for (not *.json, so readers skip it)
        seen = _cache(hk)
        ck = {r['id']: _ck(r, LABEL if r['kind'] == 'text' else ART) for r in texts + imgs}
        stale = [r for r in texts + imgs if r['id'] in done and seen.get(r['id'], ck[r['id']]) != ck[r['id']]]
        for r in stale: done.pop(r['id'], None)
        for b in _batches([r for r in texts if r['id'] not in done], batch):
            res = rater_safe(rt, LABEL + _block(b))
            done.update({k: v for k, v in res.items() if k in {r['id'] for r in b}})
            json.dump(done, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
        for r in imgs:
            if r['id'] in done:
                continue
            mime = mimetypes.guess_type(r['path'])[0] or 'image/jpeg'
            res = rater_safe(rt, ART.replace('==ID==', r['id']) + f"=={r['id']}\n", [(mime, open(r['path'], 'rb').read())])
            if not res.get(r['id']): continue          # a failed call is not an answer: ask again next time
            done[r['id']] = res[r['id']]
            json.dump(done, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
        json.dump(done, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
        seen.update({i: k for i, k in ck.items() if i in done})
        json.dump(seen, open(hk, 'w', encoding='utf-8'))

def rater_safe(rt, prompt, images=None):
    try:
        return rt.ask(prompt, images)
    except Exception as e:
        print('Rater failed, skipping this batch:', rt.name, e)
        return {}

def who(x):
    """Whose words: own, co, ai, quoted (somebody else's) or unknown. Older labels only say own true or false."""
    if x.get('who'): return x['who']
    return {True: 'own', False: 'ai'}.get(x.get('own'), 'unknown')

def merge(records, labels_dir, skills, art_status=None):
    """多数票定语域；平均分；评分者分歧太大的不用（规则只有一处：levels.admit）。
    另外按多数票定每条记录"有没有真的做"（done）：做出了东西或正在亲手做 = 1；只是想法、计划、提问、AI 代做 = 0。
    返回评分池、一致性报告、done 表。"""
    from .levels import admit
    L = {f: json.load(open(os.path.join(labels_dir, f), encoding='utf-8')) for f in sorted(os.listdir(labels_dir)) if f.endswith('.json')}
    N = len(L)
    pool, drop = [], collections.Counter()
    done, legacy = {}, 0
    for r in records:
        sk = skills.get(r['id'], [])
        if r['kind'] == 'grade':
            done[r['id']] = 1
            if r.get('pct') is not None:
                pool.append(dict(id=r['id'], date=r['date'], kind='grade', score=r['pct'], skills=sk, reg='deliberate', course=r.get('course')))
            continue
        rs = [v[r['id']] for v in L.values() if r['id'] in v and v[r['id']]]
        if r['kind'] == 'image':
            done[r['id']] = 1                # 作品本身就是做出来的东西
        elif rs:
            ds = [x.get('done') for x in rs if x.get('done') is not None]
            if ds:
                done[r['id']] = int(vote([int(d >= 1) for d in ds], 'done', N)[0])
            else:                            # 旧缓存没有 done 字段：退回旧规则，并在报告里计数
                legacy += 1
                done[r['id']] = int(vote([x.get('type') for x in rs], 'type')[0] != 'ask')
        if len(rs) < 2:
            drop['fewer than 2 raters'] += 1; continue
        if r['kind'] == 'image':
            pass          # pictures are never scored by AI: they show that something was made, not how good it is
            continue
        c = collections.Counter(x.get('reg') for x in rs).most_common(1)[0]
        reg = c[0] if c[1] * 2 > len(rs) else 'nomajority'
        if sum(1 for x in rs if x.get('fragment')) * 2 > len(rs):
            reg = 'fragment'
        w = vote([who(x) for x in rs], 'who', N)[0]
        own = w in ('own', 'co')
        sc = [x['score'] for x in rs if who(x) in ('own', 'co') and x.get('score') is not None]
        ty = vote([x.get('type') for x in rs], 'type')[0]
        if not own or len(sc) < 2:
            drop['not own work or too few scores'] += 1; continue
        v, why = admit(dict(rubric='value', scores=sc, own=w))
        if v is None:
            drop[why] += 1; continue
        pool.append(dict(id=r['id'], date=r['date'], kind='text', type=ty, own=w, score=v, skills=sk, reg=reg, n=len(rs)))
    # 一致性：每两位评分者之间的 Spearman 相关
    agree = {}
    try:
        from scipy.stats import spearmanr
        for a, b in itertools.combinations(L, 2):
            ks = [k for k in L[a] if k in L[b] and (L[a][k] or {}).get('score') is not None and (L[b][k] or {}).get('score') is not None]
            if len(ks) > 10:
                agree[f'{a} vs {b}'] = round(float(spearmanr([L[a][k]['score'] for k in ks], [L[b][k]['score'] for k in ks]).correlation), 2)
    except ImportError:
        pass
    # done 的一致性：所有评分者意见相同的比例
    same = [len({int((v.get(k) or {}).get('done', 0) >= 1) for v in L.values() if (v.get(k) or {}).get('done') is not None}) == 1
            for k in done if sum(1 for v in L.values() if (v.get(k) or {}).get('done') is not None) >= 2]
    rep = dict(dropped=dict(drop), agreement=agree,
               done=dict(made_or_doing=sum(done.values()), total=len(done), unanimous=round(sum(same) / len(same), 2) if same else None,
                         legacy_rule=legacy))
    return pool, rep, done
