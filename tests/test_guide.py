"""Why a level, corrections, goals, labels (kmap/guide.py), and the second round of the external audit's acceptance table."""
import json, os, datetime as dt
import pytest
from kmap import levels as L, guide as G, ingest, rate, estimate
from kmap.vote import vote
from test_audit import _write, CFG, LEAVES

DAY = dt.date(2026, 6, 30)
rec = lambda i, d, ty='do', **k: dict(dict(id=i, date=d, skills=['Fine arts'], type=ty, own='own', register='careful'), **k)
rat = lambda w, d, s, **k: dict(dict(work=w, date=d, skills=['Fine arts'], rubric='value', own='own', scores=[s, s]), **k)


def folder(tmp_path, recs, rates=(), **files):
    f = str(tmp_path)
    for l in ('en', 'zh'): _write(f, l, [dict(n='Fine arts', id='fa'), dict(n='Handicrafts', id='hc')])
    L.write(f, list(recs), list(rates))
    for n, o in files.items(): json.dump(o, open(os.path.join(f, n + '.json'), 'w'))
    return f


def leaf(f, i='fa', lang='en'):
    return {n['id']: n for n, _ in L._leaves_in_order(json.load(open(os.path.join(f, lang, 'kd.json')))['tree'])}[i]


def test_B06_latest_best_and_repeated_are_kept_apart(tmp_path):
    f = folder(tmp_path, [rec(f'r{i}', f'2026-0{i}-01') for i in range(1, 5)], [rat(f'r{i}', f'2026-0{i}-01', s) for i, s in zip(range(1, 5), (2, 3, 3, 2))])
    L.apply(f); w = leaf(f)['w']
    assert (w['last']['v'], w['best']['v'], w['stage']) == (2, 3, 'again')           # one setting only: not shown across settings
    assert w['miss'][0][:3] == ['score', 'B', 2.5]
    assert L.verify(f) == []


def test_stage_needs_two_settings_to_say_across(tmp_path):
    P = [rat(str(i), '2026-06-01', 3, context=c) for i, c in enumerate(('class', 'class', 'exhibition'))]
    now = L.leaf_level([rec('r', '2026-06-01')], P, DAY)
    assert G.explain([rec('r', '2026-06-01')], P, DAY, now)['stage'] == 'across'


def test_B03_one_event_is_one_practice_however_many_records():
    R = [rec('a', '2026-01-01', practice='p1', skills=['Fine arts']), rec('b', '2026-01-01', practice='p1', skills=['Handicrafts']),
         rec('c', '2026-02-01', practice='p2'), rec('d', '2026-03-01', 'argue')] + [rec(f'q{i}', '2026-01-02', 'ask') for i in range(12)]
    assert len(G.practices(R)) == 3


def test_B04_A20_correction_changes_now_but_not_what_was_known_then(tmp_path):
    R = [rec('t', '2026-03-01', outside=dict(kind='comment', by='x', verdict='meets', stage='college'), logged='2026-03-01'), rec('u', '2026-03-12', logged='2026-03-12')]
    f = folder(tmp_path, R); L.apply(f)
    assert leaf(f)['g'] == 'B'
    ch = L.correct(f, 't', '2026-03-08', 'the comment was about another piece', dict(outside=None))
    assert ch and ch[0][0] == 'Fine arts' and ch[0][1] == 'B'
    n = leaf(f); assert n['g'] == 'D' and n['w']['fix'][0]['why'].startswith('the comment') and L.verify(f) == []
    then = L.compute(f, 'en', '2026-03-05')[0][0]; assert then['now']['g'] == 'B' and len(then['recs']) == 1
    assert L.compute(f, 'en', '2026-03-09')[0][0]['now']['g'] == 'D'
    L.correct(f, 't', '2026-03-20', 'never happened', withdraw=True)
    assert leaf(f)['w']['pr'] == 1 and 'never happened' in json.dumps(leaf(f)['w'])
    before = open(os.path.join(f, 'corrections.jsonl')).read()
    with pytest.raises(ValueError): L.correct(f, 'nope', '2026-03-21', 'typo', withdraw=True)
    assert open(os.path.join(f, 'corrections.jsonl')).read() == before                # a failed correction leaves nothing behind


def test_B16_B17_the_goal_and_the_result_decide_the_step_not_the_evidence(tmp_path):
    goals = dict(current='a', goals=[dict(id='a', name='A', needs=[dict(skill='fa', level='B')]), dict(id='b', name='B', needs=[dict(skill='hc', level='D')])])
    f = folder(tmp_path, [rec('r', '2026-06-01')], goals=goals); L.apply(f)
    N = json.load(open(os.path.join(f, 'en', 'kd.json')))['now']['goals']
    assert [g['act'] for g in N] == ['untested', 'none'] and leaf(f)['w']['pr'] == 1
    acts = []
    for r in ('expected', 'opposite', 'split'):
        goals['goals'][0]['tried'] = [dict(date='2026-06-02', result=r)]
        json.dump(goals, open(os.path.join(f, 'goals.json'), 'w')); L.apply(f)
        acts.append(json.load(open(os.path.join(f, 'en', 'kd.json')))['now']['goals'][0]['act']); assert leaf(f)['w']['pr'] == 1
    assert acts == ['elsewhere', 'locate', 'conditions']


def test_B10_B18_unknown_is_never_counted_as_a_failure():
    t = G.trait_view(dict(name='x', scope='s', **{'for': list('abcde'), 'against': ['f'], 'unknown': ['g', 'h']}))
    assert (t['f'], t['a'], t['u'], t['lo'], t['hi']) == (5, 1, 2, .625, .875)
    e = G.trait_view(dict(name='x', scope='s')); assert e['lo'] is None


def test_optional_files_are_checked(tmp_path):
    f = folder(tmp_path, [rec('r', '2026-06-01')], traits=[{'name': 'x', 'scope': 's', 'for': ['missing']}], goals=dict(current='z', goals=[dict(id='a', name='A', needs=[dict(skill='nope', level='B')])]))
    P = ' '.join(G.problems(f, {'fa', 'Fine arts'}, {'r'})); assert 'missing' in P and 'nope' in P and "'z'" in P


@pytest.mark.parametrize('bad', [dict(type='made'), dict(own='mine'), dict(register='x')])
def test_bad_labels_and_duplicates_are_refused(tmp_path, bad):
    f = folder(tmp_path, [rec('r', '2026-06-01', **bad)])
    with pytest.raises(ValueError): L.load(f)
    f = folder(tmp_path, [rec('r', '2026-06-01'), rec('r', '2026-06-02')])
    with pytest.raises(ValueError): L.load(f)


def test_A05_quoted_or_unknown_words_never_show_the_person_doing_it():
    for own in ('quoted', 'unknown'): assert L.cap_at([rec('r', '2026-01-01', own=own), rec('s', '2026-06-01', own=own)], DAY) == 'E'


def test_A04_one_rater_of_several_settles_nothing():
    assert vote(['do'], 'type', 3) == ('ask', True) and vote(['do', 'do'], 'type', 3) == ('do', False) and vote(['do'], 'type', 1)[0] == 'do'


def test_A06_A07_long_notes_and_short_reports(tmp_path):
    n = tmp_path / 'n'; n.mkdir(); (n / 'a.md').write_text('A' * 4100 + 'yes'); (n / 'b.md').write_text('A' * 4100 + 'no')
    assert ingest.run([('notes', str(n))], str(tmp_path / 'r')) == 2
    assert ingest._good('模型做完了，两个能同时转') and ingest._good('Finished the model; both outputs turn.') and not ingest._good('how do I start?')


@pytest.mark.parametrize('letter', ['Absent', 'ABS', 'I', 'Incomplete', 'Not yet published', ''])
def test_A09_a_missing_result_is_not_a_pass(tmp_path, letter):
    g = dict(id='e', date='2026-01-01', kind='grade', course='X', level='College Year 1', pct=None, letter=letter, title='')
    assert L.from_pipeline([g], {'e': ['Reading']}, str(tmp_path), [], {}, CFG, LEAVES, [], {})[0] == []


def test_A09_a_real_zero_is_a_result_and_a_fail(tmp_path):
    g = dict(id='e', date='2026-01-01', kind='grade', course='X', level='Grade 11', pct=0, letter='', title='')
    r = L.from_pipeline([g], {'e': ['Reading']}, str(tmp_path), [], {}, CFG, LEAVES, [], {})[0]; assert r[0]['outside']['passed'] is False


def test_A13_one_admission_rule_that_gives_its_reason():
    assert [L.admit(dict(rubric='value', scores=s))[0] for s in ([2, 2], [2, 2.5], [3, 3, 2])] == [2, 2.25, None]
    assert 'half a point' in L.admit(dict(rubric='value', scores=[3, 2]))[1]


def test_A18_a_replaced_photo_is_rated_again(tmp_path):
    p = tmp_path / 'a.png'; p.write_bytes(b'1'); a = rate._ck(dict(id='x', kind='image', path=str(p)), 'q')
    p.write_bytes(b'2'); assert rate._ck(dict(id='x', kind='image', path=str(p)), 'q') != a != rate._ck(dict(id='x', kind='image', path=str(p)), 'other question')


def test_there_is_one_calculator():
    src = open(estimate.__file__, encoding='utf-8').read(); assert 'def value_grade' not in src and 'def run' not in src


def test_C01_C02_coverage_and_agreement_are_reported_apart():
    import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'agent_eval'))
    from calibrate import compare
    row = lambda i, s: dict(work=str(i), project=f'p{i}', task='essay', language='en', rubric='value', score=s)
    H = {str(i): row(i, '3') for i in range(20)}; M = {str(i): row(i, '3' if i < 12 else '2' if i < 16 else '') for i in range(20)}
    a = compare(H, M)['all']; assert (a['coverage'], a['agree_of_decided'], a['agree_of_all'], a['pending'], a['rated_too_low']) == (.8, .75, .6, 4, 4)
    with pytest.raises(SystemExit): compare(H, M, ['p3'])


def test_AI_never_decides_how_good_visual_work_is():
    R = [rec(f'r{i}', f'2026-0{i}-01', 'create', kind='image') for i in (1, 3, 5)]
    ai = [rat(f'r{i}', f'2026-0{i}-01', 5, rubric='ap') for i in (1, 3, 5)]
    text = [rat(f't{i}', f'2026-0{i}-02', 4) for i in (1, 3, 5)]                       # writing about art does not measure the art
    x = L.leaf_level(R, ai + text, DAY); assert (x['g'], x['pending']) == ('C', True)
    assert G.explain(R, ai + text, DAY, x)['miss'] == [['judge', 0]]
    x = L.leaf_level(R, [dict(p, source='outside', scores=[5]) for p in ai], DAY); assert (x['g'], x['pending']) == ('B', False)
