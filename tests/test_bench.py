"""Placing essays among graded samples (kmap/bench.py), with made-up samples."""
import json, os, random
import pytest
from kmap import bench as B, levels as L, guide as G
from test_guide import folder, rec, leaf

SCALE = {f's{s}{i}': s for s in range(1, 9) for i in range(3)}
right = sorted(SCALE, key=lambda c: (SCALE[c], c))


def test_a_perfect_order_passes_and_chance_fails():
    assert B.test([right, right], SCALE)['passed']
    rnd = random.Random(1); assert not B.test([rnd.sample(right, len(right)) for _ in range(3)], SCALE)['passed']


def test_an_essay_is_placed_between_its_neighbours():
    at = lambda k: B.place(right[:k] + ['X'] + right[k:], 'X', SCALE)
    assert at(18) == 6.5 and at(20) == 7 and at(0) < 1 and at(24) > 8


def boxed(tmp_path, orders):
    key = {c: dict(kind='sample', score=s, id=c) for c, s in SCALE.items()}; key['X'] = dict(kind='work', score=None, id='essay')
    json.dump(key, open(tmp_path / 'KEY.json', 'w'))
    for j, o in enumerate(orders):
        os.makedirs(tmp_path / f'judge{j}'); json.dump(dict(order=o), open(tmp_path / f'judge{j}' / 'out.json', 'w'))
    return str(tmp_path)


def test_judges_that_fail_place_nothing(tmp_path):
    rnd = random.Random(2); o = right + ['X']
    t, w = B.score(boxed(tmp_path, [rnd.sample(o, len(o)) for _ in range(2)])); assert not t['passed'] and w['essay'] is None
    with pytest.raises(ValueError): B.store(str(tmp_path), t, w, {}, '2026-01-01')


def test_from_order_to_card(tmp_path):
    (tmp_path / 'b').mkdir(); (tmp_path / 'd').mkdir()
    o = right[:20] + ['X'] + right[20:]
    t, w = B.score(boxed(tmp_path / 'b', [o, o])); assert w['essay']['scores'] == [7, 7] and w['essay']['beat']['senior'] == [[2, 2], 3]
    f = folder(tmp_path / 'd', [rec('essay', '2026-06-01', 'argue', title='My essay')])
    B.store(f, t, w, dict(essay=dict(date='2026-06-01', skills=['Fine arts'])), '2026-06-02'); L.apply(f); n = leaf(f)
    assert (n['g'], n['w']['basis'], n['w']['bench'][0]['beat']['senior']) == ('B', 'bench', [[2, 2], 3]) and L.verify(f) == []
    assert json.load(open(os.path.join(f, 'en', 'kd.json')))['now']['titles'] == {'essay': 'My essay'}
    os.remove(os.path.join(f, 'bench.json'))
    with pytest.raises(ValueError, match='bench.json'): L.load(f)          # positions without a passed test are refused


# ---------- why the gap, which way, what came of it ----------
def view(needs, res=None, **k): return G.goal_view(dict(id='g', name='g', needs=needs, **k), res or {})


def test_a_cause_is_shown_by_evidence_or_unknown():
    r = lambda g, **w: dict(now=dict(g=g, pending=False), why=w); n = [dict(skill='x', level='B')]
    c = lambda x: view(n, dict(x=x))['needs'][0]['cause']
    assert c(None) == 'experience' and c(dict(now=dict(g='C', pending=True), why={})) == 'evidence'
    assert c(r('C', best=dict(g='B'))) == 'stability' and c(r('C', best=dict(g='C'), weak=1)) == 'knowledge' and c(r('C', best=dict(g='C'))) == 'unknown'
    assert view([dict(n[0], cause='time', cause_why='two hours a week')], dict(x=r('C')))['needs'][0]['cause'] == 'time'


def test_the_answers_after_a_try_decide_the_next_kind_of_step():
    a = lambda **t: view([dict(skill='x', level='B')], tried=[dict(date='2026-01-01', **t)])
    assert a(result='expected')['act'] == 'elsewhere' and a(done='no')['act'] == 'smaller' and a(result='opposite', worked='no')['act'] == 'think'
    assert a(result='expected', worth='no')['act'] == 'rechoose' and 'self_view' in a(result='expected')['ask']


def test_broken_choices_are_named(tmp_path):
    g = dict(id='g', name='g', needs=[dict(skill='fa', level='B', cause='time')], options=[dict(id='a', do='x', good='y')], chosen='b', relates=[dict(id='z', how='x')])
    P = G.problems(folder(tmp_path, [rec('a', '2026-01-01')], goals=dict(goals=[g])), {'fa'}, {'a'})
    assert len(P) == 4, P


# ---------- defects found by the independent audit of 2026-12-22 ----------
import datetime as dt
D = dt.date(2026, 6, 30)
val = lambda i, d, s=3.0, **k: dict(dict(work=i, date=d, skills=['Fine arts'], rubric='value', own='own', scores=[s, s]), **k)
pos = lambda i, d, s, **k: dict(dict(work=i, date=d, skills=['Fine arts'], rubric='bench', own='own', scores=[s, s]), **k)
com = lambda i, d, v='meets', st='college', kind='comment': rec(i, d, outside=dict(kind=kind, by=i, verdict=v, stage=st))
THREE = [val(str(i), f'2026-0{i}-01') for i in (3, 4, 5)]
std = lambda kind, d, g: dict(skill='Fine arts', standard='x', kind=kind, date=d, level=g)


def test_an_estimate_never_overrules_measured_work_or_an_exam():
    R = [rec('a', '2026-01-01')]
    assert L.leaf_level(R, THREE, D, [std('estimate', '2026-06-01', 'D')])['g'] == 'B'
    assert L.leaf_level(R, [], D, [std('official', '2026-01-01', 'B'), std('indicator', '2026-06-01', 'D')])['g'] == 'B'


def test_a_grade_or_a_comment_is_not_doing_it_again():
    g = lambda i, d, **k: rec(i, d, outside=dict(kind='grade', by=i, stage='lower', **k))
    assert L.cap_at([g('x', '2026-01-01'), g('y', '2026-05-01')], D) == 'D' and L.cap_at([g('x', '2026-01-01', passed=False), g('x', '2026-05-01', passed=False)], D) == 'D'
    assert L.cap_at([com('x', '2026-01-01', 'below'), com('y', '2026-05-01', 'below')], D) == 'D'


def test_an_old_position_gives_way_to_newer_work():
    R = [rec('o', '2022-01-01', 'argue'), com('p', '2026-05-01')]
    assert L.leaf_level(R, [pos('o', '2022-01-01', 3)], D)['g'] == 'B' and L.leaf_level(R[:1], [pos('o', '2022-01-01', 3)], D)['g'] == 'D'


def test_every_source_is_on_the_card():
    see = lambda R, P, S=(): G.explain(R, P, D, L.leaf_level(R, P, D, S), S)
    w = see([rec('o', '2026-05-01', 'argue'), com('c', '2026-05-02')], [pos('o', '2026-05-01', 7)], [std('official', '2026-06-01', 'D')])
    assert w['basis'] == 'standard' and {d[0] for d in w['differ']} == {'judge', 'bench'} and w['said']['by'] == 'c'
    w = see([rec('o', '2026-05-01', 'argue'), com('c', '2026-05-02', 'below')], THREE)
    assert w['held'] and ['fell', 'c'] in w['differ'] and all(m[0] != 'score' for m in w['miss'])
    w = see([com('a', '2024-01-01', kind='admission'), com('c', '2026-05-02', 'below')], []); assert (w['said']['by'], w['said2']['verdict']) == ('a', 'below')
    assert see([com('g', '2026-01-01', st='graduate')], [])['basis'] == 'judge'


def test_ai_scores_of_a_picture_are_refused_whatever_skill_they_name(tmp_path):
    f = folder(tmp_path, [rec('p', '2026-01-01', kind='image')], [val('p', '2026-01-01', skills=['Handicrafts'])])
    with pytest.raises(ValueError, match='visual'): L.load(f)


def test_odd_mixtures_still_pass_the_check(tmp_path):
    for i, (R, P) in enumerate((([rec('o', '2026-05-01', 'argue')] + [rec(c, '2026-01-01', outside=dict(kind='grade', by=c, stage='college')) for c in 'xy'], [pos('o', '2026-05-01', 7, own='co')]),
                                ([rec(str(k), '2026-01-01') for k in range(3)], [val(str(k), '2026-01-01', 1, rubric='ap', source='outside') for k in range(3)]))):
        (tmp_path / str(i)).mkdir(); f = folder(tmp_path / str(i), R, P); json.dump(dict(passed=True), open(os.path.join(f, 'bench.json'), 'w')); L.apply(f); assert L.verify(f) == []


def test_a_correction_of_scores_leaves_the_position_alone(tmp_path):
    f = folder(tmp_path, [rec('o', '2026-05-01', 'argue')], [val('o', '2026-05-01'), pos('o', '2026-05-01', 7)], bench=dict(passed=True)); L.apply(f)
    L.correct(f, 'o', '2026-06-01', 'typing error', dict(scores=[2, 2]))
    assert [p['scores'] for p in L.load(f)[1]] == [[2, 2], [7, 7]]


def test_causes_are_not_guessed():
    w = lambda xs, **k: G.explain([rec('a', '2026-01-01')], [val(str(i), f'2026-0{i}-01', scores=[xs, xs], **k) for i in (3, 4, 5)], D, L.leaf_level([rec('a', '2026-01-01')], [val(str(i), f'2026-0{i}-01', scores=[xs, xs], **k) for i in (3, 4, 5)], D))
    assert 'weak' not in w([2] * 5, rows='critical') and 'weak' not in w([2, 1, 2, 2, 2]) and w([2, 1, 2, 2, 2], rows='critical')['weak'] == 1
    assert G.need_state('B', dict(now=dict(g='E', pending=False), why=dict(basis='rubric'))) == 'below'


def test_a_failed_way_is_marked_and_no_way_left_says_so():
    o = [dict(id='a', do='x', good='y', bad='z')]; v = view([], options=o, chosen='a', tried=[dict(date='2026-01-01', result='opposite', worked='no')])
    assert v['ops'][0]['failed'] and not v['ops'][0]['on'] and v['act'] == 'think'


def test_make_refuses_a_used_folder(tmp_path):
    (tmp_path / 'w').mkdir(); (tmp_path / 'w' / 'a.txt').write_text('x'); (tmp_path / 'o').mkdir(); (tmp_path / 'o' / 'old').write_text('x')
    with pytest.raises(ValueError, match='not empty'): B.make('none', str(tmp_path / 'w'), str(tmp_path / 'o'))


def test_a_course_name_in_two_languages_works():
    g = lambda i, n: rec(i, '2026-01-01', outside=dict(kind='grade', by=dict(en=n, zh='课' + n), stage='college'))
    assert L.course_cap([g('a', 'x'), g('b', 'x')], D) == 'C' and L.course_cap([g('a', 'x'), g('b', 'y')], D) == 'B'


# ---------- defects found by GPT-6.1, 2026-12-22 ----------
def test_two_reports_of_one_event_are_not_repetition():
    assert L.cap_at([rec('a', '2026-01-01', practice='one'), rec('b', '2026-03-15', practice='one')], D) == 'D'
    assert L.cap_at([rec('a', '2026-01-01', practice='one'), rec('b', '2026-03-15', practice='two')], D) == 'C'


def test_ingest_keeps_the_earliest_copy_code_reports_and_endings(tmp_path):
    from kmap import ingest as I
    for d, day in (('b', '2026-03-01'), ('a', '2025-01-01')):
        (tmp_path / d).mkdir(); (tmp_path / d / f'{day}-笔记.md').write_text('I finished the clay model today and wrote down what went wrong with the base.', encoding='utf-8')
    out = str(tmp_path / 'r.jsonl'); assert I.run([('notes', str(tmp_path / 'b')), ('notes', str(tmp_path / 'a'))], out) == 1
    assert json.loads(open(out, encoding='utf-8').readline())['date'] == '2025-01-01'
    t = 'I built this working program today and tested it on two files.\n```python\nprint(1)\n```'; assert I._good(t) and 'print' not in I._body(t)['text']
    assert I._body('a' * 20000 + ' the preceding argument is false.')['text'].endswith('is false.')


def test_both_titles_can_be_corrected(tmp_path):
    f = folder(tmp_path, [rec('a', '2026-01-01', title_zh='旧')]); L.apply(f); L.correct(f, 'a', '2026-02-01', 'typo', dict(title_zh='新'))
    assert L.load(f)[0][0]['title_zh'] == '新'
