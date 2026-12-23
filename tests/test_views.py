"""One builder for every view: same labels, same page, in both languages (kmap/views.py)."""
import json, os, random, subprocess, sys
import pytest
from kmap import levels as L, views, validate, insight, cli
from test_audit import HERE

PK = os.path.join(HERE, 'kmap')
TREE = lambda zh: dict(n='根' if zh else 'root', k=[
    dict(n='艺术' if zh else 'Arts', dom='艺术' if zh else 'Arts', k=[dict(n='手作' if zh else 'Craft', k=[dict(t='leaf', id='pots', n='陶艺' if zh else 'Pottery'), dict(t='leaf', id='wood', n='木工' if zh else 'Woodwork')])]),
    dict(n='思维习惯' if zh else 'Habits of mind', dom='思维习惯' if zh else 'Habits of mind', k=[dict(n='探究' if zh else 'Inquiry', k=[dict(t='leaf', id='ct', n='批判性思维' if zh else 'Critical thinking')])])])


def make(tmp_path, recs, rates=(), tnow='2026-06-30', langs=('zh', 'en'), **files):
    f = str(tmp_path)
    for l in langs:
        os.makedirs(os.path.join(f, l), exist_ok=True)
        json.dump(dict(tree=TREE(l == 'zh'), tnow=tnow), open(os.path.join(f, l, 'kd.json'), 'w'))
    L.write(f, list(recs), list(rates))
    for n, o in files.items(): json.dump(o, open(os.path.join(f, n + '.json'), 'w'))
    return f


rec = lambda i, d, sk='pots', ty='do', **k: dict(dict(id=i, date=d, skills=[sk], type=ty, own='own', register='careful', excerpt='x ' + i, excerpt_zh='内容 ' + i), **k)
MANY = [rec(f'r{k}', f'2025-{1 + k % 12:02d}-10', ('pots', 'wood', 'ct')[k % 3], ('do', 'create', 'argue', 'ask')[k % 4]) for k in range(36)]
kd = lambda f, l: json.load(open(os.path.join(f, l, 'kd.json')))


def test_the_two_languages_choose_the_same_things(tmp_path):
    f = make(tmp_path, MANY + [rec('b', '2025-06-01', 'pots', skills=['pots', 'ct'])]); views.build(f)
    ids = {l: {n['n']: n['id'] for n, _ in L._leaves_in_order(kd(f, l)['tree'])} for l in ('zh', 'en')}
    for pick in (lambda K: [x['n'] for x in K['strong']], lambda K: [x['n'] for x in K['plan']['lines']], lambda K: [x['p'] for x in K['syn']]):
        a, b = ([[ids[l][y] for y in x] if isinstance(x, list) else ids[l][x] for x in pick(kd(f, l))] for l in ('zh', 'en')); assert a == b
    assert validate.check(f, PK)[0] == []


def test_building_twice_changes_nothing(tmp_path):
    f = make(tmp_path, MANY); views.build(f)
    snap = lambda: {(l, n): open(os.path.join(f, l, n)).read() for l in ('zh', 'en') for n in sorted(os.listdir(os.path.join(f, l)))}
    a = snap(); views.build(f); assert snap() == a


def test_a_correction_reaches_the_summaries(tmp_path):
    f = make(tmp_path, [rec('a', '2026-01-01', outside=dict(kind='exhibition', by='jury', stage='college')), rec('q', '2026-02-01', 'ct', 'ask')]); views.build(f, {})
    assert '(B)' in kd(f, 'en')['id']['core']['claim']
    L.correct(f, 'a', '2026-03-01', 'not the jury', withdraw=True)
    K = kd(f, 'en'); assert '(B)' not in K['id']['core']['claim'] and K['id']['level']['xp'] == 1 and validate.check(f, PK)[0] == []
    L.correct(f, 'a', '2026-03-02', 'it was right after all', withdraw=False)
    assert '(B)' in kd(f, 'en')['id']['core']['claim']                         # a withdrawal can be taken back


def test_withdrawing_a_record_a_label_cites_works_and_a_failed_build_changes_nothing(tmp_path):
    f = make(tmp_path, MANY, traits=[{'name': 'x', 'scope': 's', 'for': ['r0', 'r1'], 'unknown': ['r2']}]); views.build(f)
    L.correct(f, 'r0', '2026-06-01', 'not mine', withdraw=True)
    assert kd(f, 'en')['now']['traits'][0]['f'] == 1 and validate.check(f, PK)[0] == []
    a = kd(f, 'en'); json.dump([dict(id='t')], open(os.path.join(f, 'threads.json'), 'w'))
    with pytest.raises(ValueError): views.build(f)
    assert kd(f, 'en') == a


@pytest.mark.parametrize('file,edit', [('kd', lambda k: k['id']['core'].update(claim='best in the world')), ('kd', lambda k: k['id']['level'].update(xp=999)), ('kd', lambda k: k['idt'].update(pairs=[1])),
                                       ('fore', lambda k: k.update(ok=True, items=[dict(id='x', p=.99)])), ('card', lambda k: k.clear()), ('kd', lambda k: k['tree'].update(lit=0))])
def test_check_compares_every_view_file(tmp_path, file, edit):
    f = make(tmp_path, MANY); views.build(f); p = os.path.join(f, 'en', file + '.json'); o = json.load(open(p)); edit(o); json.dump(o, open(p, 'w'))
    assert validate.check(f, PK)[0]


def test_portfolio_scores_stay_off_the_1_to_4_scale_and_late_records_are_refused(tmp_path):
    R = [rec(f'w{i}', '2026-01-01', 'ct', 'create') for i in range(3)]
    f = make(tmp_path, R, [dict(work=f'w{i}', date='2026-01-01', skills=['ct'], rubric='ap', source='outside', own='own', scores=[5]) for i in range(3)]); views.build(f)
    G = json.load(open(os.path.join(f, 'en', 'grades.json'))); assert G['ability']['curves'] == [] and len(G['art']['pts']) == 3 and kd(f, 'en')['idt']['think'] == {}
    f = make(tmp_path, [rec('a', '2026-12-01')])
    with pytest.raises(ValueError, match='after tnow'): views.build(f)


def test_a_comment_about_a_work_is_not_a_work(tmp_path):
    f = make(tmp_path, [rec('a', '2026-01-01', 'ct', 'argue'), rec('c', '2026-01-09', 'ct', 'create', outside=dict(kind='comment', by=dict(en='Prof', zh='教授'), verdict='meets', stage='college'))]); views.build(f)
    n = {l: next(n for n, _ in L._leaves_in_order(kd(f, l)['tree']) if n['id'] == 'ct') for l in ('zh', 'en')}
    assert n['en']['w']['pr'] == 1 and (n['en']['i']['judge']['by'], n['zh']['i']['judge']['by']) == ('Prof', '教授') and sum(kd(f, 'en')['practice'].values()) == 1


@pytest.mark.parametrize('sets', [dict(own='mine'), dict(type='zzz'), dict(outside=dict(kind='comment')), dict(id='q'), dict(date='soon'), dict(nothing=1)])
def test_a_wrong_correction_is_refused_and_leaves_no_trace(tmp_path, sets):
    f = make(tmp_path, [rec('a', '2026-01-01'), rec('q', '2026-02-01')]); views.build(f); a = kd(f, 'en')
    with pytest.raises(Exception): L.correct(f, 'a', '2026-03-01', 'x', sets)
    assert not os.path.exists(os.path.join(f, 'corrections.jsonl')) and kd(f, 'en') == a


def test_check_catches_hand_edits_of_anything_computed(tmp_path):
    f = make(tmp_path, MANY); views.build(f); K = kd(f, 'en')
    leaf = lambda k: next(n for n, _ in L._leaves_in_order(k['tree']) if n['g'] != 'F')
    for edit in (lambda k: leaf(k).pop('pt'), lambda k: leaf(k).pop('w'), lambda k: k.update(practice={'2026-01': 999}), lambda k: k['now'].update(changes=[['2026-06', 'Pottery', 'D', 'A', 0]])):
        c = json.loads(json.dumps(K)); edit(c); json.dump(c, open(os.path.join(f, 'en', 'kd.json'), 'w')); assert validate.check(f, PK)[0]


def test_ai_written_work_is_no_progress(tmp_path):
    f = make(tmp_path, [rec('a', '2026-06-01', own='ai', type='create')]); views.build(f); K = kd(f, 'en')
    n = next(n for n, _ in L._leaves_in_order(K['tree']) if n['id'] == 'pots')
    assert (n['g'], n['w']['basis'], n['w']['pr'], K['now']['changes']) == ('D', 'ai', 0, [])


def test_quoted_ratings_and_scores_off_the_scale(tmp_path):
    P = [dict(work=f'w{i}', date='2026-01-01', skills=['pots'], rubric='value', own='quoted', scores=[3, 3]) for i in range(3)]
    f = make(tmp_path, [rec('a', '2026-01-01')], P); assert L.compute(f)[0][0]['now']['pending']
    f = make(tmp_path, [rec('a', '2026-01-01')], [dict(P[0], own='own', scores=[9, 9])])
    with pytest.raises(ValueError): L.load(f)


def test_known_uses_nothing_dated_later(tmp_path):
    f = make(tmp_path, [rec('a', '2026-01-01'), rec('c', '2026-03-20', outside=dict(kind='comment', by='t', verdict='meets', stage='college'))],
             standards=[dict(skill='pots', standard='x', kind='official', date='2026-04-01', level='A')])
    assert L.compute(f, 'en', '2026-03-05')[0][0]['now']['g'] == 'D'


def test_broken_guide_files_give_a_message(tmp_path):
    f = make(tmp_path, MANY, goals=dict(goals=[dict(id='g')]), threads=[dict(id='t')])
    with pytest.raises(ValueError, match='goals.json'): views.build(f)


@pytest.mark.parametrize('recs', [[], [rec('a', '2026-01-01', 'pots', 'ask')]])
def test_empty_and_tiny_data_build(tmp_path, recs):
    f = make(tmp_path, recs); views.build(f); assert validate.check(f, PK)[0] == []


def test_a_first_run_maps_every_record(tmp_path):
    """The demo's own work folder can hide a broken cache; this one starts from nothing."""
    c = json.load(open(os.path.join(HERE, 'examples', 'demo', 'kmap.json'))); c.update(work=str(tmp_path / 'w'), out=str(tmp_path / 's' / 'index.html'))
    json.dump(c, open(tmp_path / 'k.json', 'w'))
    r = subprocess.run([sys.executable, '-m', 'kmap', 'run', '--config', str(tmp_path / 'k.json')], cwd=HERE, capture_output=True, text=True); assert r.returncode == 0, r.stderr
    R = [json.loads(x) for x in open(tmp_path / 'w' / 'data' / 'records.jsonl')]; assert len(R) > 55
    assert sum(n['g'] != 'F' for n, _ in L._leaves_in_order(json.load(open(tmp_path / 'w' / 'data' / 'en' / 'kd.json'))['tree'])) > 25


def test_C03_random_records_get_no_probability(tmp_path):
    shown = 0
    for seed in range(8):
        rnd = random.Random(seed); R = []
        for y in (2022, 2023, 2024, 2025):
            for m in range(1, 13):
                for s in ('pots', 'wood', 'ct'):
                    if rnd.random() < .06: R.append(rec(f'{s}{y}{m}', f'{y}-{m:02d}-05', s))
        f = make(tmp_path / str(seed), R, tnow='2025-12-31'); views.build(f)
        E = json.load(open(os.path.join(f, 'en', 'fore.json')))['ev']; shown += any(e['ok'] for e in E.values())
    assert shown <= 1
