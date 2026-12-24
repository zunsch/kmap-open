# The data folder

The page is a shell. Everything it shows comes from one data folder, so any producer can make a page:
kmap's own pipeline (`kmap run`), an AI agent following [AGENT.md](AGENT.md), or your own export.

```
mydata/
  zh/  kd.json  card.json  evx.json  fore.json  arch.json  grades.json
  en/  (the same six files, same data, other language)
```

You write the evidence; kmap writes the views. A language folder starts as a `kd.json` with only `tree` and `tnow`;
`kmap views` computes the levels and writes all six files, in both languages. (Own exporters may write them directly; the
sections from `kd.json` on describe their format.) Build and check:

```
python -m kmap views --data mydata      # levels and every view, from records.jsonl

python -m kmap check --data mydata      # rule checks only
python -m kmap page  --data mydata --out site
```

`page` runs `check` first and refuses to build if a rule is broken.

## Levels

Levels are letters `F E D C B A S` (F = unlit). The rule behind every level:

* **cap**: what the dated evidence shows when nothing has been measured: F none; E only asked about; D done once; C done again
  at least 45 days later (a rule of thumb for repetition, not a measure of skill); a qualified person's
  favourable judgement counts for the stage it was made at (`upper` C, `college` B); two passed college courses B; A a body of work; S peer level.
* **quality** is a blind rubric score turned into a letter (see AGENT.md).
* **Measured work decides.** With 3 or more rated works the cap is raised to the measured quality (at most B; at most C
  when the newest qualified comment says the work falls short), so a missing comment or date never lowers it.
* When a skill has fewer than 3 rated works, its quality is pending and the letter is the cap;
  the page marks it "quality pending". When quality is higher, the page shows `C+` and says why the cap holds it back.

`check` enforces: the shown level, the panel's cap / quality / final and the timeline all agree.

## records.jsonl and ratings.json (the evidence)

Put these two files at the top of the data folder (next to `zh/` and `en/`). `python -m kmap levels` computes
every level from them, and `check` refuses a data folder whose levels differ from what they give.

`records.jsonl`, one labelled piece of evidence per line:

```json
{"id": "r12", "date": "2025-03-20", "skills": ["Handicrafts"], "type": "do", "own": "own",
 "register": "careful", "outside": null, "excerpt": "trimmed a mug and pulled a handle", "excerpt_zh": "修了杯底，拉了把手"}
{"id": "g1", "date": "2025-05-20", "skills": ["Handicrafts"], "type": "do", "own": "own",
 "register": "careful", "outside": {"kind": "grade", "by": "Intro to Ceramics", "stage": "college"}}
```

| field | values |
|---|---|
| `skills` | leaf names as written in one language folder's tree (or a leaf's `alias`) |
| `type` | `ask`, `argue`, `read`, `create`, `reflect`, `do` |
| `own` | `own`, `co`, `ai`, `quoted` (somebody else's words pasted in), `unknown`; the last three never show the person doing it |
| `register` | `careful`, `casual`, `venting`, `exercise` |
| `outside` | `null`, or `kind` (`admission`, `publication`, `exhibition`, `comment`, `grade`) and `by`; a `comment` needs `verdict` (`meets`, `mixed`, `below`) and, when it is `meets`, the `stage` it was judged at; admission, publication and exhibition may give `stage` (`upper` if absent); a `grade` needs `stage` (`lower`, `upper`, `college`, `graduate`) and may have `passed: false` |
| `practice` | optional: one id shared by all records of the same event, so it counts once |
| `logged` | optional date it was written down, for `kmap levels --known` |
| `title`, `title_zh`; `kind`, `status`; `pct`, `letter`, `level`, `course`, `item`, `task` | optional, for the views: a short title; `image` or `grade`; `finished`, `exercise`, `prototype`; the result of a course, compared only with the same level and task |
| `private` | optional `true`: counts as evidence, no excerpt is shown |

The cap on a day uses only records dated on or before it: F none; E only `ask`, `reflect` or venting; D done
(`do`, `create`, `argue`, `read`) once, or only AI-written; C own non-venting doing on dates at least 45 days
apart. A favourable judgement by someone qualified and passed courses raise it to the stage they were given at. When judgements disagree, the one with the most authority decides: [AUTHORITY.md](AUTHORITY.md).

A grade row with neither a score nor a letter is not evidence. When kmap's own pipeline makes the records,
raters' labels are combined by strict majority; a tie goes to the least-claiming value (an unresolved "did
they do it?" counts as not shown), so the order of the raters' files never matters (`kmap/vote.py`). Excerpts
are written only when `show_excerpts` is on.

`ratings.json`, blind-rated works:

```json
[{"work": "w3", "date": "2026-10-05", "skills": ["Critical thinking"], "rubric": "value", "own": "own",
  "scores": [[3, 3, 2, 3, 3], [3, 2, 3, 3, 3]]}]
```

`source` is `ai` (default) or `outside`. Visual work (`"rubric": "ap"`, or a skill with `kind: "image"` records) is decided only by
`outside` scores; one is enough for a work.
`"rubric": "bench"` entries are written by `kmap bench score`: each judge's position on one scale (1 to 6 grade-10 scores, 7 a final-year A paper, 8 a graduate A
paper; 6.5 B, 4 C, 2 D) and `beat`, how many samples it was put above. They need `bench.json`, the record that the judges passed the test. They decide
before a rubric score of the same skill.
`context` (optional: class, exhibition, commission...) lets the page say a level was reached in more than one setting.
`"rows": "critical"` (optional) says the five numbers are the Critical Thinking rows in their published order, so the weakest row can name the cause of a gap.
`scores` has one entry per rater: a list of VALUE row scores (1 to 4) or one number; for `"rubric": "ap"`, one
number per rater (1 to 5). A work is left out when raters differ by 2 or more on a row or by 0.5 or
more on average (row scores), by more than 0.5
(one overall VALUE score) or by more than 1 (AP). Its scores are kept, the card says how
many works were left out, and none of them counts as a zero. Each `work` counts once (the latest rating of it). VALUE and AP works are never
averaged together: on a given day the AP works decide if there are at least 3, otherwise the VALUE works.
Quality is the recency-weighted mean (half-life 6 months) minus one standard error; with fewer than 3 kept works
of a rubric it is pending.

### standards.json (optional): skills with their own scale

Some skills already have a recognised scale: languages (CEFR, HSK, JLPT), music grades, chess ratings, sport
times. Do not force them through records and works. Put the results in `standards.json` beside `records.jsonl`:

```json
[{"skill": "Language acquisition", "standard": "CEFR", "kind": "official", "date": "2026-03-01",
  "result": "B2", "level": "B"}]
```

`kind` says what the result rests on, and limits the level: `official` (an exam or certificate, no limit),
`school` (a school result on that scale, at most B), `indicator` (counted from the person's data by a stated
rule, at most C), `estimate` (someone's judgement with no test, at most C). From its date on, the newest
result is the skill's level, up or down; before it, records decide as usual. Write how `result` maps to
`level` in your rules file before you apply it. The card shows the standard and the raw result.

### corrections.jsonl (optional): fixing the evidence

Never edit an old line. `python -m kmap correct --data mydata --id r12 --set own=ai --why "the chat shows an AI wrote it"`
(or `--withdraw`, or `--restore` to take that back) adds a line here, recomputes everything, prints which skills changed, and the card shows the reason.
`python -m kmap levels --data mydata --known 2026-03-01` prints what could be judged on that day, before later fixes.

### Placing essays among graded ones

```
python -m kmap bench fetch --anchors samples
python -m kmap bench make  --anchors samples --works my_essays --out box
# each judge gets only box/judgeN and writes box/judgeN/out.json
python -m kmap bench score --out box --data mydata --skills essays.json
```

`essays.json`: `{"work id": {"date": "...", "skills": [...], "own": "own"}}`. Keep `samples/` and `box/` out of anything you publish.

### goals.json, threads.json, traits.json, refs.json (optional)

Any text may be a string or `{"en": "...", "zh": "..."}`. `check` verifies every skill and record they name. None of them can change a level.

```json
{"current": "talk", "goals": [{"id": "talk", "name": "Give a clear ten-minute talk", "why": "...", "done_when": "...",
  "needs": [{"skill": "Oral communication", "level": "B", "cause": "skill", "cause_why": "both recordings run over time"}],
  "asks": [{"n": "What the event asks of speakers", "u": "https://..."}], "cost": "three evenings a week", "relates": [{"id": "book", "how": "same material"}],
  "options": [{"id": "a", "do": "...", "good": "...", "bad": "...", "src": {"n": "...", "u": "..."}}], "chosen": "a", "chosen_why": "...",
  "step": {"date": "2026-06-01", "do": "...", "why": "...", "if_yes": "...", "if_no": "...", "stop": "..."},
  "tried": [{"date": "2026-06-12", "result": "split", "done": "yes", "changed": "...", "worked": "unsure", "new": "...", "self_view": "...", "worth": "yes", "note": "...", "record": "r40",
             "measures": [{"name": "slowest output", "before": 2.0, "after": 2.6, "unit": "turns per turn"}]}]}]}
```

* `goals.json`: the person chooses `current`; leave it out when they have not. kmap works out each gap: `split` (raters
  disagree), `untested`, `below`, `none`, `met`. `result` is `expected`, `opposite` or `split`, and decides the kind of next
  step (try elsewhere, find the cause, check the conditions). `option` in a try names the way that was used. `cause` is why the gap is there: `knowledge`, `understanding`, `judgement`, `skill`,
  `experience`, `stability`, `evidence`, `time`, `environment`; without it kmap says only what the evidence shows, or `unknown`. Each cause has its own kind of
  action (read, explain, argue the other side, drill, make, repeat, test, cut, change conditions). `options` are the ways to get there; the person chooses.
  After a try, `done`, `changed`, `worked`, `new`, `self_view` and `worth` are the six questions; the page lists the ones not answered, and the answers decide
  the next kind of step (smaller, another way, another goal). A `step` older than the latest result is no longer shown.
  `measures` are shown one by one, never added up.
* `threads.json`: `[{"id", "title", "last" (date), "question", "next", "tried", "links": [{"n", "u"}], "skills", "goal", "status"}]`,
  unfinished lines of work. The newest open one of the current goal is shown first.
* `traits.json`: `[{"name", "scope", "for": [record ids], "against": [...], "unknown": [...], "test"}]`. Unknown is never a failure.
* `refs.json`: `{"Skill": [{"level": "B", "name": "...", "url": "...", "note": "..."}]}`, real works to compare with.

### works.json and works/ (optional: the Works page)

Finished work only, to look at. It changes no level; put the evidence in `records.jsonl` as well if it should count. Any text may be a string or one per language.

```json
{"groups": [{"id": "course", "name": "Ceramics course", "note": "optional line above the list"}],
 "works": [{"id": "bowl", "kind": "object", "title": "Wide bowl", "date": "2025-05-20", "date_note": "how the date is known", "form": "Ceramics", "material": "stoneware",
   "size": "27 x 14 cm", "made_for": "...", "group": "course", "own": "own", "scores": [{"v": "A", "by": "who gave it"}], "comments": [{"by": "...", "text": "..."}],
   "about": "the maker's own words", "note": "...", "skills": ["Handicrafts"], "images": ["works/bowl-1.jpg"], "texts": [{"name": "Final", "file": "works/bowl.txt"}]}]}
```

* `kind`: `object` (it has a physical form) or `text` (it has none: a story, a poem, a paper). There are only these two.
* `minor`: `true` puts it below the main works, under "Exercises and process".
* `date`: `YYYY`, `YYYY-MM` or `YYYY-MM-DD`; leave it out when it is not known. `own`: `own`, `co` (with an AI), `ai`, or leave it out when not known.
* `scores` and `comments` come from somebody else, with their name. kmap never scores a work itself.
* Pictures (`jpg`, `png`, `webp`, `gif`) and texts (`txt`, `md`) must be inside `works/`; `check` stops at a missing one. `kmap page` copies the pictures beside the page.

In the desktop app the same page adds, changes and removes works. A picture is drawn again in the window first (upright, at most 2400 pixels, as JPEG, without the hidden data that can
say where it was taken); the program accepts it only if its bytes are a picture, and gives it a name of its own. Texts come from `.docx`, `.txt`, `.md` or by pasting. Nothing goes at one click:
a work gets `dropped` (a date), a picture or an older text moves to the work's `removed` list, and the page offers both back until they are erased for good. `kmap page` leaves all of these out.

`kmap levels` writes the result to `now`, `practice` (times done per month) and each leaf's `w` (why this level) and `pt`
(months from which its quality was pending or measured) in `kd.json`. Do not write these by hand.

## texts.json, state.json, history/

* `texts.json` (optional, hand-made folders): sentences in kd.json or arch.json that name a level, as templates, so they follow every change:
  `{"en": {"id.class.mainWhy": "Strongest: metaethics ({level:Metaethics})"}}`. Placeholders are listed in `kmap/refresh.py`. In a folder without `views.json`,
  `kmap levels` also recomputes rank, XP, fields, directions, pairs and reached milestones, and `check` compares all of kd.json with the evidence.
* `state.json`: what the desktop app keeps for you (self ratings, ticks, view choices). It is not evidence.
* `history/`: copies the desktop app makes of a file before it changes it (the last 200).

## kd.json

| key | what it is |
|---|---|
| `tnow` | the date the data describes, `YYYY-MM-DD` |
| `months` | every month from the first record to `tnow`, `YYYY-MM`, in order; the timeline slider uses it |
| `tree` | the skill tree (below) |
| `regions` | `[[region name, [top branch names]], ...]` the coloured rings around the tree |
| `strong`, `syn`, `dir`, `sc`, `sccount`, `scn`, `dsum`, `latent`, `backtest` | your tree: strongest skills, cross-domain combinations, directions, combination candidates, hidden interests and their back-test |
| `id` | the Who I am view: `level`, `attrs`, `class` (work direction), `core` (main line of thought), `want`, `spectra`, `think`, `paths`, `idn` (five identity nodes `[name, text, [linked skills], date]`, level node 4th, work direction 3rd), `heads`, `tlStart` |
| `attrDoms` | the fields on the attribute radar |
| `bn` | optional: field name → branch name in your tree |
| `grow`, `val`, `th`, `bk` | growth path segments, blind-rated pieces for the level card, per-skill thought ratings, reading list per period |
| `valStart` | optional start date of the level card's time axis |
| `titleFix` | optional: shown name for a title |
| `plan` | the default plan: `periods` (each with `id`, `day` hours), `lines`, `method`, `msNote` |
| `idt`, `axons` | learning-activity series and links between skills seen together. `idt.think.<k>` has `y` (by year: `[mean, count]`) and, preferably, `m` (by month): with `m` the Who I am view at any month uses only that month and earlier; with `y` only, a year counts once it is over |
| `site.txt` | optional: your own wording for any text hook (keys in `kmap/shell/txd.zh.json`); placeholders like `{scn}` are filled by the page |

### Tree nodes

Every node has `n` (name) and `t` (`root`, `hub`, `axis`, `cat`, `branch`, `q`, `leaf`). Non-leaves have `k`
(children), `g` (best level below), `lit`, `tot`. A leaf:

| key | what it is |
|---|---|
| `g` | level shown now |
| `dom` | field it belongs to |
| `tl` | timeline `[[YYYY-MM, level], ...]`; the page shows the level of the latest month on or before the slider |
| `id` | stable leaf id, the same in every language folder (the untranslated name works); languages are paired by it |
| `i` | panel: `cap`, `q`, `f` (= `g`), `ev` (evidence count), `note`, optional `plus` (`ext`, `time` or `ask`: why the cap holds quality back), optional `judge` (`by`, `kind`, `date`, `blind`: whose written judgement decided, and what the blind rating was), optional `std` (`name`, `result`: the level comes from `standards.json`), optional `qs: "pending"` (fewer than 3 rated works: `q` stays empty and `g` = `cap`) |
| `why0` | `[first date, first evidence]` |
| `e1`, `e2`, `en` | earliest and latest evidence `[date, excerpt]`, evidence count |
| `nq` | optional quality note `{est, note}` |
| `proj` | optional forecast for the future layer |

### Fields of `id` and `idt` the page reads

`kmap/insight.py` (`build`) writes all of them and is the reference. The ones agents most often miss:

* `idt.pairs`: `[{"doms": [field, field], "works": [["2026-03-01", false], ...], "top": [skill names], "qtop": [skill names], "cls": direction name}]`,
  `works` is each such work's date and whether it has outside recognition; one entry per pair of fields that some work uses together (one such work is enough to list it). The page itself
  decides whether it is a work direction (2 or more works, 45 or more days apart).
* `idt.habits`: `{"2026": [["Maker", 12], ...]}`, record counts by role per year (Questioner, Arguer, Reader, Maker, Reflector, Doer, in the page's language), for the title. A course grade
  is recognition, not an activity: leave it out of `habits`.
* `id.idn`, `id.core`, `id.want`, `id.class`, `id.spectra`, `id.paths`: the texts and lists of the Who I am view.

## card.json, evx.json

`card.json`: per skill name, the data of its card (momentum `m`, interest `i`, done `d`, wanted `w`, probability `p`,
kind `k`, prerequisite `pre`, state `st`). `evx.json`: evidence id → excerpt text.

## fore.json

The future layer: `items`, `combos`, `far`, `path`, `ev` (back-test), `sc`, `fam`, `ok` (false when there is
not enough history), `now`; optional `anch` (rabbit hole → anchoring skill) and `namefix` (shown names).

## arch.json

The career chain: `series` (monthly move counts), `K` (move names), `backtest`, `tab` (per half-year),
`CL` (move → [title, skill, one line]), `next` (next steps `{w, t, d, m, k}`), `later`, optional `from` (first month shown).

## grades.json

| key | what it is |
|---|---|
| `school` | records `{src, sub, course, d, v (percent), raw, letter, gr (column level), lv (course level), sys}`; optional `final` (the final grade of a course: in the overview, a month and a year that have final grades show those and not the assignments) and `gp` (its grade points when the letter scale is too coarse, such as 3.7 for A-) |
| `ability` | `{curves: [{src, sub, d, v, n, se}], rows: [{k, v, n}]}` VALUE-scale ability curves. `se` is the standard error: a change smaller than the error is shown as no change. All curves must come from the same raters, or they cannot be compared. `rows` are the five parts of an argument (`issue`, `evidence`, `context`, `position`, `conclusion`); the lowest names the next exercise |
| `art` | `{pts, ex, curve, off}` work scores |
| `t0`, `t1` | time range, `YYYY-MM` |
| `scale` | `[[letter, lowest %, grade points, description], ...]` from the highest letter down |
| `opt` | optional: `pal` (colours), `levels` (course levels in order), `srcs`, `sysDates`, `lvl` (shown level names), `noOverview` (sources left out of the overview), `artFrom` |
