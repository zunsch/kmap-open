"""Acceptance tests for the 2026-12 audit (ids refer to the external report's acceptance table).

Each test changes one input and states the result that must hold now. They run offline on synthetic input and
the repository's mock raters; none of them measures how accurate real ratings are.
"""
import datetime as dt, itertools, json, os, subprocess
from unittest.mock import patch
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from kmap import levels as L, ingest, rate, estimate, insight, shell_export, cli
from kmap.vote import vote

TODAY = dt.date(2026, 6, 30)


@pytest.fixture(scope='module', autouse=True)
def demo_built():
    # A01 and A22 use the demo's mock votes; build them once if this is a fresh clone (offline, mock raters)
    if not os.path.exists(os.path.join(HERE, 'examples', 'demo', 'work', 'labels')):
        subprocess.run(['python3', '-m', 'kmap', 'run', '--config', 'examples/demo/kmap.json'], cwd=HERE, check=True,
                       capture_output=True)
CFG = dict(estimate.DEFAULT)
LEAVES = {'Reading': 'Habits of mind', 'Fine arts': 'Arts', 'Written communication': 'Habits of mind',
          'Handicrafts': 'Arts'}


# ---------- A01: the same votes give the same map whatever order the raters' files are read in ----------
def test_A01_rater_file_order_does_not_change_any_level():
    demo = os.path.join(HERE, 'examples', 'demo')
    work = os.path.join(demo, 'work')
    if not os.path.exists(os.path.join(work, 'labels')):
        pytest.skip('run the demo once first: python -m kmap run --config examples/demo/kmap.json')
    R = [json.loads(x) for x in open(os.path.join(work, 'records.jsonl'), encoding='utf-8')]
    tree = json.load(open(os.path.join(HERE, 'kmap', 'data', 'default_tree.json'), encoding='utf-8'))
    leaves = cli.leaves_of(tree)
    conf = json.load(open(os.path.join(demo, 'kmap.json'), encoding='utf-8'))
    S = rate.map_skills(R, list(leaves), None, os.path.join(work, 'skills.json'))
    labels = os.path.join(work, 'labels')
    files = sorted(f for f in os.listdir(labels) if f.endswith('.json'))
    cfg = dict(estimate.DEFAULT, **conf['rules'])
    seen = set()
    for order in itertools.permutations(files):
        with patch('os.listdir', return_value=list(order)):
            pool, _, done = rate.merge(R, labels, S)
            recs, rates = L.from_pipeline(R, S, labels, pool, done, cfg, leaves, cfg['reflection_skills'], estimate.offsets(pool, leaves, cfg))
        names = list(leaves)
        fin, _ = L.compute_core([(n, None) for n in names], recs, rates, conf['now'])
        seen.add(json.dumps({names[i]: (f['now'], f['tl'], f['why']) if f else None for i, f in fin.items()}, sort_keys=True))
    assert len(seen) == 1


def test_A02_A03_summaries_are_built_from_the_final_levels(tmp_path):
    # rebuild now, so this checks the current code and not an old demo folder
    subprocess.run(['python3', '-m', 'kmap', 'run', '--config', 'examples/demo/kmap.json'], cwd=HERE, check=True, capture_output=True)
    for lang in ('en', 'zh'):
        K = json.load(open(os.path.join(HERE, 'examples', 'demo', 'work', 'data', lang, 'kd.json'), encoding='utf-8'))
        lv = {n['n']: n['g'] for n, _ in L._leaves_in_order(K['tree'])}
        assert K['strong'] and all(x['g'] == lv[x['n']] for x in K['strong'])
        assert K['id']['level']['xp'] == sum(L.GV(g) for g in lv.values())


def test_the_rating_cache_follows_content(tmp_path):
    class Rater:
        name, calls = 'r', 0
        def ask(self, prompt, images=None):
            Rater.calls += 1
            return {'t': {'type': 'do', 'score': 3}}
    n = []
    for text in ('one', 'one', 'two'):
        rate.label([dict(id='t', kind='text', text=text)], [Rater()], str(tmp_path)); n.append(Rater.calls)
    assert n == [1, 1, 2]


def test_A04_votes_need_a_strict_majority_and_ties_never_depend_on_order():
    assert vote(['do', 'ask'], 'type') == ('ask', True) == vote(['ask', 'do'], 'type')
    assert vote(['do', 'do', 'ask'], 'type') == ('do', False)
    assert vote(['do', 'arg', 'create'], 'type')[0] == vote(['create', 'arg', 'do'], 'type')[0] == 'arg'
    assert vote([None, 'finished'], 'status') == ('finished', False)


# ---------- input ----------
def test_A06_A07_A08_ingest(tmp_path):
    n = tmp_path / 'notes'; n.mkdir()
    (n / '0.md').write_text('A' * 140 + 'yes', encoding='utf-8')
    (n / '1.md').write_text('A' * 140 + 'no', encoding='utf-8')
    (n / '2.md').write_text('A' * 140 + 'no', encoding='utf-8')            # an exact copy still counts once
    assert ingest.run([('notes', str(n))], str(tmp_path / 'r.jsonl')) == 2
    assert ingest._good('今天已经做完了模型，两个输出都可以同时转动。')
    assert not ingest._good('ok thanks')
    p = tmp_path / 'pics'; p.mkdir(); (p / 'a.png').write_bytes(b'x')
    assert next(ingest.art(str(p)))['status'] is None


def test_A08_photos_judged_prototypes_by_all_raters_are_not_rated_works(tmp_path):
    photos = [dict(id=f'p{i}', date='2026-01-03', kind='image', title='x', status=None) for i in range(5)]
    sk = {p['id']: ['Fine arts'] for p in photos}
    for j in 'abc':
        (tmp_path / f'{j}.json').write_text(json.dumps({p['id']: dict(score=4, status='prototype') for p in photos}))
    pool, _, done = rate.merge(photos, str(tmp_path), sk)
    recs, rates = L.from_pipeline(photos, sk, str(tmp_path), pool, done, CFG, LEAVES, [], {})
    assert rates == [] and all(r['register'] == 'exercise' for r in recs)


# ---------- levels ----------
def test_A09_a_grade_row_with_no_result_is_not_evidence(tmp_path):
    g = dict(id='e', date='2026-01-01', kind='grade', course='X', pct=None, letter='', title='')
    recs, _ = L.from_pipeline([g], {'e': ['Reading']}, str(tmp_path), [], {}, CFG, LEAVES, [], {})
    assert recs == []
    g2 = dict(g, letter='B+')
    recs, _ = L.from_pipeline([g2], {'e': ['Reading']}, str(tmp_path), [], {}, CFG, LEAVES, [], {})
    assert L.cap_at(recs, TODAY) == 'D'          # one upper-school course


def test_A10_three_low_rated_works_turn_pending_into_measured_quality():
    # Intended rule (the person chose it): with fewer than 3 rated works the map shows the evidence cap and says
    # "quality pending"; the third work gives a measured quality, which can be lower. The panel says which.
    recs = [dict(date='2026-01-01', type='do', own='own', register='careful', outside={'kind': 'grade', 'by': 'A', 'stage': 'college'}), dict(date='2026-01-01', type='do', own='own', register='careful', outside={'kind': 'grade', 'by': 'B', 'stage': 'college'})]
    works = [dict(date='2026-01-0%d' % (i + 1), work=i, rubric='value', scores=[1, 1]) for i in range(3)]
    out = [L.leaf_level(recs, works[:n], TODAY) for n in (1, 2, 3)]
    assert [(o['g'], o['pending']) for o in out] == [('B', True), ('B', True), ('D', False)]   # VALUE 1.0 is D


def test_A11_the_same_work_rated_three_times_is_one_work():
    recs = [dict(date='2026-01-01', type='do', own='own', register='careful', outside={'kind': 'comment', 'verdict': 'mixed'})]
    same = [dict(work='same', date='2026-01-01', rubric='value', scores=[3, 3])] * 3
    assert L.leaf_level(recs, same, TODAY)['pending'] is True


def test_A12_rubrics_are_never_mixed_and_order_does_not_matter():
    mk = lambda rs: [dict(date='2026-01-01', work=i, rubric=r, source='outside', scores=[3, 3]) for i, r in enumerate(rs)]
    a = mk(['ap', 'value', 'value'])
    assert L.quality_at(a, TODAY) is None and L.quality_at(a[::-1], TODAY) is None
    b = mk(['ap', 'ap', 'ap', 'value', 'value', 'value'])
    assert L.quality_at(b, TODAY) == L.quality_at(b[::-1], TODAY) == 'D'     # artworks decide: AP 3 -> D


def test_A17_a_later_artwork_does_not_remove_earlier_writing(tmp_path):
    for j in 'abc':
        (tmp_path / f'{j}.json').write_text(json.dumps({'t': dict(score=3), 'later': dict(score=4)}))
    t = dict(id='t', date='2026-01-03', kind='text', title='x', skills=['Fine arts'], type='do', reg='deliberate')
    later = dict(id='later', date='2026-05-01', kind='image', title='x', status='finished', skills=['Fine arts'], reg='deliberate')
    for pool in ([t], [t, later]):
        links = {p['id']: p['skills'] for p in pool}
        _, rates = L.from_pipeline(pool, links, str(tmp_path), pool, {k: 1 for k in links}, CFG, LEAVES, [], {})
        assert 't' in [p['work'] for p in rates if p['date'] <= '2026-01-31']


def test_A18_the_mapping_cache_follows_content(tmp_path):
    class Probe:
        calls = 0
        def ask(self, prompt):
            Probe.calls += 1
            return {'t': {'skills': ['Reading' if 'SYNTH_STORY' in prompt else 'Fine arts']}}
    probe, out = Probe(), []
    for text in ('SYNTH_STORY', 'SYNTH_STORY', 'SYNTH_PAINTING'):
        r = rate.map_skills([dict(id='t', kind='text', text=text)], ['Reading', 'Fine arts'], probe, str(tmp_path / 'm.json'))
        out.append((Probe.calls, r['t']))
    assert out == [(1, ['Reading']), (1, ['Reading']), (2, ['Fine arts'])]


def test_A19_excerpts_stay_out_when_they_are_switched_off(tmp_path):
    marker = 'KMAP_SYNTHETIC_MARKER_7193'
    t = dict(id='t', date='2026-01-03', kind='text', title=marker, text='x')
    recs, _ = L.from_pipeline([t], {'t': ['Fine arts']}, str(tmp_path), [], {'t': 1}, dict(CFG, show_excerpts=False), LEAVES, [], {})
    assert marker not in json.dumps(recs)


def _write(folder, lang, leaves):
    os.makedirs(os.path.join(folder, lang), exist_ok=True)
    tree = dict(n='root', t='root', k=[dict(n='Arts', t='cat', dom='Arts', k=[dict(t='leaf', **l) for l in leaves])])
    json.dump(dict(tree=tree, tnow='2026-06-30'), open(os.path.join(folder, lang, 'kd.json'), 'w', encoding='utf-8'))


def test_A21_languages_are_paired_by_leaf_id_not_by_position(tmp_path):
    f = str(tmp_path)
    _write(f, 'en', [dict(n='Fine arts', id='fa'), dict(n='Handicrafts', id='hc')])
    _write(f, 'zh', [dict(n='手工艺', id='hc'), dict(n='美术', id='fa')])          # other order
    L.write(f, [dict(id='r', date='2026-01-01', skills=['Fine arts'], type='do', own='own', register='careful')], [])
    L.apply(f)
    zh = {n['n']: n['g'] for n, _ in L._leaves_in_order(json.load(open(os.path.join(f, 'zh', 'kd.json')))['tree'])}
    assert zh == {'美术': 'D', '手工艺': 'F'}
    assert L.verify(f) == []


def test_A22_thinking_skills_do_not_depend_on_the_order_of_domains():
    demo = os.path.join(HERE, 'examples', 'demo', 'work')
    if not os.path.exists(os.path.join(demo, 'labels')): pytest.skip('run the demo once first')
    tree = json.load(open(os.path.join(HERE, 'kmap', 'data', 'default_tree.json'), encoding='utf-8'))
    R = [json.loads(x) for x in open(os.path.join(demo, 'records.jsonl'), encoding='utf-8')]
    S = rate.map_skills(R, list(cli.leaves_of(tree)), None, os.path.join(demo, 'skills.json'))
    got = []
    for tr in (tree, dict(tree, k=list(reversed(tree['k'])))):
        z = insight.build(tr, {}, R, S, insight.consensus(os.path.join(demo, 'labels')), {}, '2026-06-30', 'en', {}, [], [])[0]
        got.append(sorted(v['n'] for v in z['idt']['think'].values()))
    assert got[0] == got[1]


# ---------- views ----------
def test_B12_a_three_skill_combination_needs_one_record_with_all_three():
    links = {'ab': ['Fine arts', 'Written communication'], 'bc': ['Written communication', 'Handicrafts'],
             'ac': ['Fine arts', 'Handicrafts'], 'a': ['Fine arts'], 'b': ['Written communication'], 'c': ['Handicrafts']}
    tree = dict(n='root', k=[dict(n='Arts', t='domain', k=[dict(n='Fine arts', t='leaf'), dict(n='Handicrafts', t='leaf')]),
                             dict(n='Habits of mind', t='domain', k=[dict(n='Written communication', t='leaf')])])
    rows = [dict(id=s, title='x', source='e', kind='text', date='2026-01-03', text='X') for s in links]
    res = {s: dict(g='C', tl=[], first='2026-01', last='2026-06', ev=[], est=None) for s in LEAVES if s != 'Reading'}
    lab = {s: dict(own=True, type='ask' if len(s) > 1 else 'do', done=0 if len(s) > 1 else 2) for s in links}
    k, *_ = shell_export.export(tree, res, rows, links, {s: int(len(s) == 1) for s in links}, [], '2026-06-30', {}, lang='en', lab=lab, curves={})
    assert sum(len(x['m']) == 3 for x in k['sc']['做过']) == 0


def test_B13_equal_forecast_scores_stay_in_one_bin():
    import ast
    src = open(os.path.join(HERE, 'kmap', 'insight.py'), encoding='utf-8').read()
    fn = next(x for x in ast.walk(ast.parse(src)) if isinstance(x, ast.FunctionDef) and x.name == 'calib')
    ns = {}; exec(compile(ast.Module(body=[fn], type_ignores=[]), 'calib', 'exec'), ns)
    assert ns['calib']([(1, False)] * 15 + [(1, True)] * 15) == [(1, 0.5)]


def _node(script):
    return json.loads(subprocess.check_output(['node', '-e', script], text=True, cwd=HERE, env={**os.environ, 'TZ': 'UTC'}))


def test_A14_A16_B14_B15_page_functions():
    script = r"""
    const fs=require('fs');const src=n=>fs.readFileSync('kmap/shell/'+n+'.js','utf8');
    const id=src('idview'),g=src('grades'),p=src('plan');const result={};
    { const ST={src:new Set(['school']),smooth:true};const TNOW='2026-12-31';
      const KD={idt:{think:{one:{n:'X',max:4,y:{'2026':[2.5,2]},m:{'2026-01':[1,1],'2026-12':[4,1]}},
                            yr:{n:'Y',max:4,y:{'2026':[2.5,2]}}}}};
      const lines=id.split('\n').filter(s=>/function (yearFrac|thinkAt)\(/.test(s)).join('\n');
      const marks={pts:[{d:0,v:100,gr:'High school',src:'school'},{d:20,v:80,gr:'College',src:'school'}]};
      const same={pts:[{d:0,v:100,gr:'College',src:'school'},{d:20,v:80,gr:'College',src:'school'}]};
      eval(lines+"\n"+g.slice(g.indexOf('function visPts('),g.indexOf('function aggByDate('))+
        "\nresult.cross=valAt(marks,10);result.same=valAt(same,10);const J=thinkAt('2026-06-30');result.june=J[0];result.juneYearly=J[1];result.dec=thinkAt('2026-12-31')[0];"); }
    function trial(hours,percent,train){const KD={syn:[],plan:{periods:[{id:'p',day:2,weeks:13,from:'2026-01-01'}],
        lines:[{id:'x',n:'X',tiers:[{h:2,ms:[['target','C',8]]},{h:4,ms:[['target','C',5]]}],trains:train?['related']:[]}]}};
      const store={get:()=>null,set:()=>{}},byName=new Map(),GV=g=>'FEDCBAS'.indexOf(g);let r;
      eval(p.slice(0,p.indexOf('function lvAtFuture('))+"\nPST.alloc.p={x:hours};PST.done=percent;r=[1,2,3].map(()=>{const v=runPlan();return {target:v.hits.find(x=>x.nm==='target')?.date||null,related:v.hits.find(x=>x.nm==='related')?.g||null,acc:PLAN.lines[0]._u||0}})");
      return r}
    result.two=trial(2,100,false)[0].target;result.four=trial(4,100,false)[0].target;result.redraw=trial(2,70,true);
    console.log(JSON.stringify(result));"""
    r = _node(script)
    assert r['cross'] == 100 and r['same'] == 90                 # A14: no line drawn between school stages
    assert r['june']['cnt'] == 1 and r['june']['v'] == 1         # A16: June sees only January
    assert r['juneYearly']['v'] is None                          # yearly-only data: an unfinished year is unknown
    assert r['dec']['cnt'] == 2 and r['dec']['v'] == 2.5
    assert r['two'] == '2026-02-26' and r['four'] == '2026-02-05'            # B14
    assert len({json.dumps(x) for x in r['redraw']}) == 1 and abs(r['redraw'][0]['acc'] - 18.2) < 1e-6   # B15


# ---------- outside standards (standards.json) ----------
def _std(tmp_path, stds, recs=()):
    f = str(tmp_path)
    for lang in ('en', 'zh'): _write(f, lang, [dict(n='French', id='fr'), dict(n='Painting', id='pa')])
    L.write(f, list(recs), [])
    json.dump(stds, open(os.path.join(f, 'standards.json'), 'w'))
    return f


def test_a_standard_sets_the_level_from_its_date_and_can_go_down(tmp_path):
    f = _std(tmp_path, [dict(skill='French', standard='CEFR', kind='official', date='2026-03-01', result='B2', level='B'),
                        dict(skill='French', standard='CEFR', kind='official', date='2026-05-01', result='A2', level='D')],
             [dict(id='r', date='2026-01-10', skills=['French'], type='ask', own='own', register='casual'),
              dict(id='p', date='2026-01-10', skills=['Painting'], type='do', own='own', register='careful')])
    assert L.apply(f) == [] and L.verify(f) == []
    for lang in ('en', 'zh'):
        n = {x['id']: x for x, _ in L._leaves_in_order(json.load(open(os.path.join(f, lang, 'kd.json')))['tree'])}
        assert n['fr']['tl'] == [['2026-01', 'E'], ['2026-03', 'B'], ['2026-05', 'D']]
        assert n['fr']['g'] == 'D' and n['fr']['i']['std'] == {'name': 'CEFR', 'result': 'A2'}
        assert n['pa']['g'] == 'D' and 'std' not in n['pa']['i']          # other skills are not touched


def test_a_skill_known_only_from_a_standard_still_lights_up(tmp_path):
    f = _std(tmp_path, [dict(skill='French', standard='CEFR', kind='school', date='2026-03-01', result='B1', level='C')])
    L.apply(f)
    n = L._leaves_in_order(json.load(open(os.path.join(f, 'en', 'kd.json')))['tree'])[0][0]
    assert n['g'] == 'C' and n['tl'] == [['2026-03', 'C']] and n['e1'] == ['2026-03', 'CEFR B1'] and L.verify(f) == []


@pytest.mark.parametrize('kind,level', [('estimate', 'B'), ('indicator', 'B'), ('school', 'A'), ('guess', 'D')])
def test_a_weak_basis_cannot_claim_a_high_level(tmp_path, kind, level):
    f = _std(tmp_path, [dict(skill='French', standard='CEFR', kind=kind, date='2026-03-01', level=level)])
    with pytest.raises(ValueError): L.apply(f)
