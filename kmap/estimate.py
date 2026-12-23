"""Settings of `kmap run`, the official-score shift, and the ability curves of the grade axis.

No level is computed here. There is one calculator, kmap/levels.py; the curves below use its rated works and its
"recent works, minus one standard error" number, so a curve and a card can never disagree about the same works.
"""
import collections, datetime as dt

GROUP = {'arg': 'analysis', 'read': 'analysis', 'create': 'creation', 'self': 'reflection', 'do': 'practice', 'ask': 'inquiry', 'art': 'work'}

DEFAULT = dict(
    # Reflective writing only counts as quality evidence for these skills (VALUE Lifelong Learning, reflection row).
    reflection_skills=['Foundations and skills for lifelong learning', 'Integrative learning'],
    allowed={},      # which kinds of writing may measure a field, e.g. {"Philosophy": ["analysis"], "Sports": []}; fields not listed accept all
    anchors=[],      # official-score calibration: [{"domain":"Arts and humanities","official":5,"from":"2025-05","to":"2026-05"}]
    # 同阶段常见水平（VALUE 1 到 4），画成参考线。默认值的来源见 METHOD.md，可按自己的阶段改。
    norms=[{'v': 2.0, 'label': 'Typical early undergraduate', 'label_zh': '大学低年级常见'},
           {'v': 2.35, 'label': 'Typical near graduation', 'label_zh': '大学临近毕业平均'}],
    external=[],     # outside recognition: [{"skill":"Fine arts","date":"2024-06-15","level":"B","note":"Juried show, accepted"}]
)

def months(first, last):
    y, m = int(first[:4]), int(first[5:7])
    out = []
    while f'{y}-{m:02d}' <= last[:7]:
        out.append(f'{y}-{m:02d}-15'); m += 1
        if m > 12: y, m = y + 1, 1
    return out


def offsets(pool, leaf_dom, cfg):
    """Mean equating: the average rater score of the works an official result covers is moved onto that result.
    It says where the raters' scale sits, not what one work would have scored; raw scores are kept beside it."""
    out = {}
    for a in cfg['anchors']:
        xs = [p['score'] for p in pool if p['kind'] == 'image' and p.get('status') == 'finished' and a['from'] <= p['date'][:7] <= a['to']
              and any(leaf_dom.get(s) == a['domain'] for s in p['skills'])]
        if xs: out[a['domain']] = round(a['official'] - sum(xs) / len(xs), 2)
    return out


def curves(rates, leaf_dom, now, first=None):
    """{"field\u00b7kind of work": [[month, value, number of works, standard error]]}. A month uses only works dated up to it, a point
    needs 3 works, and the value is the same lower bound the levels use."""
    from . import levels as L
    grp = collections.defaultdict(list)
    for p in rates:
        for d in {leaf_dom.get(s) for s in p['skills']} - {None}:
            grp[f"{d}\u00b7{GROUP.get(p.get('kind'), 'analysis')}"].append(p)
    out = {}
    for k, ps in sorted(grp.items()):
        rub = ps[0].get('rubric', 'value')
        for m in months(min(p['date'] for p in ps), now):
            day = min(L._end(m[:7]), L._day(now))
            W = L.rated_works(ps, day)[0].get(rub, [])
            if len(W) >= 3: out.setdefault(k, []).append([m[:7], round(L.lower_bound(W, day), 3), len(W), round(max(L.spread(W, day)[1], .05), 3)])
    return out


ROWS = ('issue', 'evidence', 'context', 'position', 'conclusion')


def rows(rates):
    """The five rows of VALUE Critical Thinking, averaged over the person's own rated arguments (3 or more). Shows which part is weakest."""
    W = [[sum(x[i] for x in p['scores']) / len(p['scores']) for i in range(5)] for p in rates
         if p.get('rows') == 'critical' and p.get('own', 'own') == 'own' and p['scores'] and all(isinstance(x, list) and len(x) == 5 for x in p['scores'])]
    return [dict(k=k, v=round(sum(w[i] for w in W) / len(W), 2), n=len(W)) for i, k in enumerate(ROWS)] if len(W) >= 3 else []
