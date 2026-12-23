"""One rule for combining raters' labels, used everywhere a majority is taken.

A value wins only with a strict majority of the raters who gave one, and at least two of them when the run has
two or more raters (`raters`). Without it (a 1-1 or 1-1-1 split) the
result does not depend on which rater's file was read first: the least-claiming value wins, in a fixed order
per field (an unresolved "did they do it?" counts as not shown). `tied` reports that this happened.
"""
import collections

# least claiming first
ORDER = {
    'type': ['ask', 'self', 'read', 'arg', 'create', 'do', 'art'],
    'status': ['prototype', 'exercise', 'unfinished', 'finished'],
    'reg': ['venting', 'dispute', 'fragment', 'casual', 'deliberate'],
    'own': [False, True],
    'who': ['unknown', 'quoted', 'ai', 'co', 'own'],
    'done': [0, 1, 2],
}


def vote(values, field, raters=1):
    vs = [v for v in values if v is not None]
    if not vs:
        return None, False
    c = collections.Counter(vs)
    top, n = c.most_common(1)[0]
    if n * 2 > len(vs) and n >= min(2, raters):
        return top, False
    order = ORDER.get(field, [])
    rank = lambda v: (order.index(v) if v in order else len(order), str(v))
    best = max(c.values())
    if best < min(2, raters) and len(vs) == 1 and order: return order[0], True      # one rater alone settles nothing
    return min((v for v in c if c[v] == best), key=rank), True
