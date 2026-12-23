"""Compare ratings with independent human ratings of the same works (needs real people's scores; none ship with kmap).

  python agent_eval/calibrate.py human.csv model.csv [--dev dev_projects.txt]

Both files: work,project,task,language,rubric,score   (score empty = no clear judgement)
--dev lists the projects that were used while writing rules or prompts. They are refused: versions and translations
of one project count as the same project, and a test on material the rules were tuned on proves nothing.
"""
import csv, collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kmap.guide import letter

ORDER = 'FEDCBAS'


def read(p):
    return {r['work']: r for r in csv.DictReader(open(p, encoding='utf-8'))}


def compare(H, M, dev=()):
    over = sorted({r['project'] for r in H.values()} & set(dev))
    if over: raise SystemExit('these projects were used to write the rules, so they cannot test them: ' + ', '.join(over))
    out = {}
    groups = collections.defaultdict(list)
    for w, h in H.items():
        if h['score'] == '': continue
        for k in ('all', f"task:{h['task']}", f"rubric:{h['rubric']}", f"language:{h['language']}"): groups[k].append((h, M.get(w)))
    for k, ps in groups.items():
        dec = [(letter(h['rubric'], float(h['score'])), letter(h['rubric'], float(m['score']))) for h, m in ps if m and m['score'] != '']
        d = [ORDER.index(b) - ORDER.index(a) for a, b in dec]
        n, c, same = len(ps), len(dec), sum(x == 0 for x in d)
        out[k] = dict(works=n, decided=c, pending=n - c, coverage=round(c / n, 2), agree_of_decided=round(same / c, 2) if c else None, agree_of_all=round(same / n, 2),
                      off_by=dict(zero=same, one=sum(abs(x) == 1 for x in d), two_or_more=sum(abs(x) > 1 for x in d)),
                      rated_too_high=sum(x > 0 for x in d), rated_too_low=sum(x < 0 for x in d))
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    dev = [x.strip() for x in open(a[a.index('--dev') + 1], encoding='utf-8') if x.strip()] if '--dev' in a else []
    if not dev: print('note: no --dev list given, so overlap with material used to write the rules was not checked', file=sys.stderr)
    print(json.dumps(compare(read(a[0]), read(a[1]), dev), indent=1))
