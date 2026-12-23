"""Node names in the page language.

The default tree ships with checked Chinese names (data/names.zh.json). Any other name that is not in the
page language (a custom tree, a skill someone added) is translated once by the first rater and cached in
work/names.<lang>.json, so the same name always gets the same translation. Translations are display only:
scoring always uses the original names.
"""
import json, os, re

HERE = os.path.dirname(__file__)
CJK = re.compile(r'[一-鿿]')
LANG_NAME = {'zh': 'Simplified Chinese', 'en': 'English'}

PROMPT = """TASK=translate
Translate each name below into {lang}. They are names of fields of study, skills, or groups of skills in a
knowledge map. Use the standard term a university catalogue would use (for example the official names of
UNESCO ISCED-F fields or AAC&U VALUE outcomes when a name is one of them). Keep each name short, keep its
meaning exact, and do not add explanations.
Return only a JSON object that maps every input name, unchanged, to its translation.

NAMES:
{names}
"""


def all_names(tree):
    out = []
    def w(n):
        out.append(n['n'])
        if n.get('dom'): out.append(n['dom'])
        for c in n.get('k', []) or []: w(c)
    w(tree)
    return list(dict.fromkeys(out))


def needs(name, lang):
    return (lang == 'zh') != bool(CJK.search(name))


def table(tree, lang, work, rater=None):
    """Return {original name: name in lang} for every node name in the tree."""
    zh = json.load(open(os.path.join(HERE, 'data', 'names.zh.json'), encoding='utf-8'))
    known = zh if lang == 'zh' else {v: k for k, v in zh.items()}
    cache_p = os.path.join(work, f'names.{lang}.json')
    cache = json.load(open(cache_p, encoding='utf-8')) if os.path.exists(cache_p) else {}
    names = all_names(tree)
    T = {}
    missing = []
    for n in names:
        if not needs(n, lang): T[n] = n
        elif n in known: T[n] = known[n]
        elif n in cache: T[n] = cache[n]
        else: missing.append(n)
    if missing and rater is not None and rater.provider != 'mock':
        for i in range(0, len(missing), 60):
            part = missing[i:i + 60]
            try:
                got = rater.ask(PROMPT.format(lang=LANG_NAME[lang], names='\n'.join('- ' + x for x in part)))
            except Exception as e:
                print('translation failed, keeping original names:', e)
                break
            for x in part:
                y = got.get(x) if isinstance(got, dict) else None
                if isinstance(y, str) and y.strip() and not needs(y.strip(), lang):
                    cache[x] = T[x] = y.strip()
        os.makedirs(work, exist_ok=True)
        json.dump(cache, open(cache_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    left = [n for n in names if n not in T]
    if left:
        print(f'{len(left)} names kept untranslated (no rater for translation):', ', '.join(left[:8]))
    for n in left: T[n] = n
    return T


def apply(T, tree, res, skills_of):
    """Copies of the tree, results and record->skills mapping with names in the page language."""
    t = lambda s: T.get(s, s)
    def tr(n):
        d = dict(n, n=t(n['n']))
        if n.get('t') == 'leaf': d.setdefault('id', n.get('id') or n['n'])   # stable id = untranslated name
        if n.get('dom'): d['dom'] = t(n['dom'])
        if n.get('k'): d['k'] = [tr(c) for c in n['k']]
        return d
    leaves = []
    def w(n):
        if n.get('t') == 'leaf': leaves.append(n['n'])
        for c in n.get('k', []) or []: w(c)
    w(tree)
    seen = {}
    for s in leaves:
        if t(s) in seen and seen[t(s)] != s:
            raise ValueError(f'two skills would get the same name {t(s)!r}: {seen[t(s)]!r} and {s!r}; fix data/names.zh.json or the names cache in work/')
        seen[t(s)] = s
    return tr(tree), {t(k): v for k, v in res.items()}, {rid: [t(s) for s in sk] for rid, sk in skills_of.items()}
