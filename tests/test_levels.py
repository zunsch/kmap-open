"""The level rules, one case each (docs/DATA.md, docs/AGENT.md)."""
import datetime as dt
from kmap.levels import cap_at, quality_at, leaf_level

D = dt.date.fromisoformat
GOOD = {'kind': 'comment', 'by': 'teacher', 'verdict': 'meets', 'stage': 'college'}
SCHOOL = dict(GOOD, stage='upper')
COLLEGE = lambda n: {'kind': 'grade', 'by': n, 'stage': 'college'}
def r(date, type='do', own='own', register='careful', outside=None):
    return dict(date=date, type=type, own=own, register=register, outside=outside, skills=['x'])

def test_no_evidence_is_F():
    assert cap_at([], D('2026-01-01')) == 'F'

def test_only_asked_is_E():
    assert cap_at([r('2025-01-01', 'ask'), r('2025-09-01', 'ask')], D('2026-01-01')) == 'E'

def test_done_once_is_D():
    assert cap_at([r('2025-04-05')], D('2026-01-01')) == 'D'

def test_exactly_45_days_is_C_and_44_is_D():
    assert cap_at([r('2025-02-03'), r('2025-03-20')], D('2026-01-01')) == 'C'
    assert cap_at([r('2025-02-03'), r('2025-03-19')], D('2026-01-01')) == 'D'

def test_a_favourable_judgement_shows_the_stage_it_was_made_at_and_no_more():
    at = lambda st: cap_at([r('2025-05-20', outside=dict(GOOD, stage=st))], D('2026-01-01'))
    assert [at(s) for s in ('lower', 'upper', 'college', 'graduate')] == ['D', 'C', 'B', 'B']      # praise is not an automatic B

def test_only_evidence_up_to_the_day_counts():
    recs = [r('2025-02-03'), r('2025-03-20'), r('2025-05-20', outside=GOOD)]
    assert [cap_at(recs, D(x)) for x in ('2025-02-28', '2025-03-31', '2025-05-31')] == ['D', 'C', 'B']

def test_venting_and_ai_work_do_not_make_repeats():
    assert cap_at([r('2025-01-01', register='venting'), r('2025-06-01', register='venting')], D('2026-01-01')) == 'E'
    assert cap_at([r('2025-01-01', own='ai'), r('2025-06-01', own='ai')], D('2026-01-01')) == 'D'

def test_ai_written_work_is_never_recognition():
    assert cap_at([r('2025-01-01', own='ai', outside=GOOD)], D('2026-01-01')) == 'D'

def p(date, scores, own='own', rubric='value'):
    return dict(date=date, scores=scores, own=own, rubric=rubric, skills=['x'])

def test_fewer_than_3_rated_works_is_pending_and_shows_the_cap():
    L = leaf_level([r('2025-05-20', outside=COLLEGE('A')), r('2025-05-20', outside=COLLEGE('B'))], [p('2025-06-01', [3, 3])], D('2026-01-01'))
    assert L == dict(g='B', cap='B', q=None, pending=True, plus=None)

def test_disagreeing_raters_drop_the_work():
    assert quality_at([p('2025-01-01', [3, 3]), p('2025-02-01', [3, 3]), p('2025-03-01', [2.0, 3.0])], D('2026-01-01')) is None

def test_quality_above_cap_gives_plus():
    recs = [r('2025-01-01'), r('2025-06-01')]                       # cap C
    works = [p(d, [3.8, 3.8]) for d in ('2025-01-01', '2025-03-01', '2025-06-01')]
    L = leaf_level(recs, works, D('2025-07-01'))
    assert (L['g'], L['q'], L['plus']) == ('B', 'A', 'ext')

def test_co_written_work_counts_at_most_C():
    works = [p(d, [3.8, 3.8], own='co') for d in ('2025-01-01', '2025-03-01', '2025-06-01')]
    assert quality_at(works, D('2025-07-01')) == 'C'


# ---------- authority (docs/AUTHORITY.md) ----------
LOW = [p(d, [1.6, 1.6]) for d in ('2025-01-01', '2025-03-01', '2025-05-01')]
TWICE = [r('2025-01-01'), r('2025-06-01')]

def test_a_qualified_judge_outranks_blind_ratings_and_both_are_shown():
    L = leaf_level(TWICE + [r('2025-06-01', outside=GOOD)], LOW, D('2025-07-01'))
    assert L['g'] == 'B' and L['judge'] == {'by': 'teacher', 'kind': 'comment', 'date': '2025-06-01', 'stage': 'college', 'blind': 'C'}
    assert 'judge' not in leaf_level(TWICE + [r('2025-06-01', outside=GOOD)], LOW, D('2025-05-31'))      # not before its date

def test_a_mixed_comment_leaves_it_to_the_ratings_and_a_bad_one_holds_it_at_C():
    two = [r('2025-06-01', outside=COLLEGE('A')), r('2025-06-01', outside=COLLEGE('B'))]
    high = [p(d, [3.8, 3.8]) for d in ('2025-01-01', '2025-03-01', '2025-05-01')]
    mk = lambda v: TWICE + two + [r('2025-06-01', outside=dict(GOOD, verdict=v))]
    assert leaf_level(mk('mixed'), high, D('2025-07-01'))['g'] == 'B'
    assert leaf_level(mk('below'), high, D('2025-07-01'))['g'] == 'C'

def test_a_selecting_body_outranks_one_teacher_even_an_older_one():
    jury = r('2025-02-01', outside={'kind': 'exhibition', 'by': 'jury', 'stage': 'college'})
    L = leaf_level([jury, r('2025-06-01', outside=dict(GOOD, verdict='below'))], [], D('2025-07-01'))
    assert L['g'] == 'B' and L['judge']['by'] == 'jury'

def test_co_written_work_cannot_carry_a_judgement():
    assert cap_at([r('2025-01-01', own='co', outside=GOOD)], D('2026-01-01')) == 'D'

def test_a_course_shows_its_own_stage_and_one_course_shows_less():
    g = lambda st, n, **k: r('2025-06-01', 'ask', outside=dict(kind='grade', by=n, stage=st, **k))
    day = D('2026-01-01')
    assert [cap_at([g(s, 'x')], day) for s in ('upper', 'college', 'graduate')] == ['D', 'C', 'B']
    assert [cap_at([g(s, 'x'), g(s, 'y')], day) for s in ('upper', 'college', 'graduate')] == ['C', 'B', 'B']
    assert cap_at([g('college', 'x'), g('college', 'x')], day) == 'C'                    # the same course twice is one course
    assert cap_at([g('college', 'x', passed=False)], day) == 'E'


def test_a_missing_comment_or_date_does_not_hold_measured_work_down():
    day = D('2026-06-30')
    recs = [dict(id=f'r{i}', date=f'2026-06-0{i}', skills=['x'], type='create', own='own', register='careful') for i in (1, 2, 3)]
    pcs = [dict(work=f'r{i}', date=f'2026-06-0{i}', skills=['x'], rubric='value', own='own', scores=[3, 3]) for i in (1, 2, 3)]
    assert leaf_level(recs, pcs, day)['g'] == 'B'                 # 3 rated works, nobody commented, one week
    assert leaf_level(recs, pcs[:2], day)['pending']              # 2 works measure nothing
    recs[2]['outside'] = dict(kind='comment', by='teacher', verdict='below')
    assert leaf_level(recs, pcs, day)['g'] == 'C'                 # a qualified "falls short" still outranks the raters


# ---------- outside positions (kmap/bench.py) ----------
def b(date, pos, own='own', w='e'):
    return dict(work=w, date=date, scores=pos, own=own, rubric='bench', skills=['x'])

def test_a_high_school_teacher_cannot_hold_the_level_down_or_lift_it_above_school():
    day = D('2025-07-01'); high = [p(d, [3, 3]) for d in ('2025-01-01', '2025-03-01', '2025-05-01')]; rec = TWICE + [r('2025-06-01', outside=SCHOOL)]
    assert leaf_level(rec, high, day)['g'] == 'B'                 # the scale sees higher than the course did
    x = leaf_level(rec, [], day); assert (x['g'], x['pending']) == ('C', False)
    low = [p(d, [1, 1]) for d in ('2025-01-01', '2025-03-01', '2025-05-01')]
    assert leaf_level(rec, low, day)['g'] == 'C'                  # and does not go below what the teacher saw

def test_the_position_among_graded_essays_decides_over_teacher_and_rubric():
    day = D('2025-07-01'); rec = TWICE + [r('2025-06-01', outside=GOOD)]
    x = leaf_level(rec, LOW + [b('2025-06-01', [5, 5, 5])], day); assert (x['g'], x['placed']) == ('C', True)
    x = leaf_level(TWICE, LOW + [b('2025-06-01', [7, 7, 7])], day); assert x['g'] == 'B'
    assert leaf_level(TWICE, [b('2025-06-01', [7, 5, 7])], day)['pending']                     # the judges do not agree
    assert leaf_level(TWICE, [b('2025-06-01', [7, 7], own='co')], day)['g'] == 'C'               # written with an AI
    assert leaf_level(TWICE, [b('2025-05-01', [7, 7]), b('2025-06-01', [7, 7], own='co', w='f')], day)['g'] == 'B'
    # a ceiling is not a finding: a co-written essay never pulls down what the person showed alone
    assert leaf_level(TWICE + [r('2025-06-01', outside=GOOD)], [b('2025-06-01', [7, 7], own='co')], day)['g'] == 'B'
    assert leaf_level(TWICE, [p(d, [3, 3]) for d in ('2025-01-01', '2025-03-01', '2025-05-01')] + [b('2025-06-01', [7, 7], own='co')], day)['g'] == 'B'
