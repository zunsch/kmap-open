# Method

**English** | [中文](METHOD.zh-CN.md)

These are kmap's scoring rules. Rules should be fixed before you look at results; any rule added after seeing results should be marked as added afterwards.

## Principles

1. **Construct validity** (Messick): each ability is measured only with a rubric built for it, and each piece counts only toward what it can actually show.
2. **Best work, not every word**: venting, arguments, throwaway lines, fragments, ungraded exercises and unsubmitted work never lower a quality score. They can only show that you touched or did something.
3. **Time-aware**: each month uses only material that existed by then. Recent work weighs more (default half-life 0.5 years, adjustable per domain). Old weak work does not stand for the present.
4. **A level must match the outside world**: C is good upper-secondary work, B is college work. A teacher's comment shows only that the work meets the stage of that course. When a teacher and an AI rubric disagree, the piece is compared with real essays other people already graded, and that position decides; nothing is averaged ([AUTHORITY.md](docs/AUTHORITY.md)).
5. **No forced numbers**: with fewer than 3 qualifying pieces, quality is reported as "not estimated yet".

## Register (labelled independently by several raters, majority vote)

`deliberate` (written with some care) → can count toward quality. `casual` → shows only that something was done or asked. `venting`, `dispute`, `fragment` → never scored. No majority → not scored.

## Rubrics

| Kind of piece | Rubric | Range |
|---|---|---|
| argument | AAC&U VALUE Critical Thinking | 1–4 |
| reading of a text or work | AAC&U VALUE Reading | 1–4 |
| creative writing | AAC&U VALUE Written Communication, plus originality | 1–4 |
| practical problem | AAC&U VALUE Problem Solving | 1–4 |
| reflection | AAC&U VALUE Foundations and Skills for Lifelong Learning (reflection row) | 1–4 |
| question | Graesser & Person question depth; Getzels problem construction (shown, never a level: a question is not a work) | 1–4 |
| visual work | **never rated by AI.** Only a result from outside: an exam or portfolio score, a jury, admission, a teacher's written comment | 1–5 for an official portfolio score |

## Which evidence counts where

By default every domain accepts every kind of evidence. You can narrow this per domain in the config (`rules.allowed`), for example `{"Philosophy and ethics": ["analysis"]}`, or set a domain to `[]` so text never scores it (useful for physical skills). Reflective writing counts only for reflective skills (`rules.reflection_skills`). A skill that has photos of finished work is judged on the work itself, not on writing about it. When a skill has evidence of two kinds, the kind with more evidence is used; they are not averaged together.

## Rater agreement

Text: pieces where raters differ by 2 or more points are dropped. The report gives the Spearman correlation for every pair of raters.

## Visual work

AI looks at a picture only to say whether it is finished. In a small test on one portfolio with an official
result, AI raters scored the works well below that result, and the teachers' marks were too close together to show whether AI can tell strong from weak work. So its opinion of a picture is not used, and writing about art does not measure the art either. Outside scores go in
`ratings.json` with `"source": "outside"`, or in `standards.json`.

## Levels

| Level | Meaning | Condition |
|---|---|---|
| E | touched | asked, thought about, planned |
| D | did it | actually did it at least once (see "Did it, or only thought about it") |
| C | skilled | placed among grade-10 essays scored 4 to 6; or rated 1.5 or more (VALUE) or 3.5 or more (official portfolio score); or recognised by an upper-secondary teacher or an undergraduate admission. Not measured yet: done again at least 45 days later |
| B | advanced | placed above top-scored grade-10 essays; or rated 2.5 or more (VALUE) or 4.5 or more (official portfolio score), or a favourable judgement by a college-level teacher or jury, an official result at that level, or two passed college courses |
| A | a body of work | all three: a coherent body of finished work; sustained for more than a year with progress; selective recognition outside school (editor acceptance, juried award, curated exhibition, formal publication; self-publishing does not count) |
| S | peer level | treated as a peer by professionals in the field (cited, reviewed, invited to speak or write) |

**When 3 or more works have been rated on a published scale, the result on that scale is the level**, up to B, even if nobody has commented on the work and whatever the dates. The conditions above decide only when nothing has been measured ("quality pending"); then the letter says what was done, not how well. A needs the body of work described above.

A letter that has not been measured is marked "not measured" everywhere. It still says how often something was done, but
wherever ability is compared (the attribute radar, the rank, the strongest skills, combinations, goals) it counts as D at most.
The 45 days are a rule of thumb for "did it again, not in one go"; they prove repetition, never quality.

## Compared with real essays (`kmap bench`)

Your essays go into a pile of essays people have already graded, names and marks hidden, and at least two judges who do not see each other put the pile
in order. The samples are grade-10 essays scored 1 to 6 (ASAP 2.0) and A papers by final-year and graduate students (MICUSP).

The judges are tested before your essays are looked at: every sample is placed as if its mark were unknown. Agreement (quadratic weighted kappa) under 0.70, fewer
than 90% within one step, or marks that are on the whole half a step too high or too low means the result is thrown away. First use, December 2026: three AI judges, 26 samples, kappa 0.88, all within one step, bias 0.00.
What it cannot show is listed in [AUTHORITY.md](docs/AUTHORITY.md).

## From a gap to an action

Each gap says why it is there. What you have not said, kmap says only from evidence, or `not known yet`.

| missing | do |
|---|---|
| knowledge | read |
| understanding | explain it to someone, find an analogy |
| judgement | write the other side first, then answer it |
| skill | drill one point, with quick feedback |
| experience | make one smallest complete piece |
| stability | do it again on a different task |
| evidence | have finished work tested |
| time, conditions | shrink the goal; get the one thing most needed |

After a try there are six questions: is it done, did the ability change, did the method work, what new problem came up, was something you believed about yourself wrong, is the
direction still worth it. The answers decide whether the next step is smaller, another method, another goal, or another task.

## What each number measures

| number | measures | changes when |
|---|---|---|
| level of a skill | what the recent work shows on that skill's scale | new work is rated, someone qualified judges it, an exam result arrives |
| latest, best | two single works | a newer or a better work is rated; the best one stays |
| reached once / again / in another setting | how firmly the level is held | another work, or a work in a different `context`, reaches the same letter |
| times done | distinct things you did; one event counts once, however many skills, photos or notes | you do something |
| XP and Lv | how widely you have spread over the tree | any skill changes letter. It is not ability |
| forecast % | how often past topics in the same position came back | shown only if it beats the base rate on later months it never saw |

## One calculator

Every level, curve, summary, card and plan comes from `kmap/levels.py`. Rules that used to live elsewhere are gone. Which
ratings are usable is decided in one place (`levels.admit`), with the reason kept. Later fixes go in `corrections.jsonl`; the
original line is never edited, and `kmap levels --known DATE` shows what could be judged on that day.


## Did it, or only thought about it

Each text record gets a `done` label from every rater; the majority decides.

| done | Meaning | Examples |
|---|---|---|
| 2 | A finished thing you made exists | a drawing, an object, a dish, a plant you grew, your own essay or poem, code you wrote that runs, a trade you placed |
| 1 | The text may be a question, but you are clearly doing it by hand | "the basil I planted is turning yellow", "my bread collapsed in the oven again" |
| 0 | Only an idea, plan, wish, "I want to…", a question about how to start, or something an AI wrote or did for you | |

`done ≥ 1` counts as **D**; `0` counts only as **E**. Photos of work and grade records count as done. When unsure, raters give 0.

Why two "yes" levels: asking only "is there a finished product?" wrongly marks ongoing hands-on work (gardening, painting in progress) as not done. Why not keywords: a keyword rule ("made", "finished", "wrote") counts plans like "I want to make a VR game" as done, and misses real essays that never use those words. The run report gives the share of records where all raters agreed. Older caches without `done` fall back to the old rule, and the report counts how many did.

## Stage reference lines

VALUE rubrics are designed to span the whole of undergraduate study (1 is the starting point, 4 the capstone), so 2 is not "half marks": it is the most common level among undergraduates. Absolute scores alone make people think they are doing badly, so the curves show stage reference lines and each skill card says how far above or below the typical level the estimate is. Defaults:

| Line | Value | Source |
|---|---|---|
| Typical early undergraduate | 2.0 | University of Toledo, VALUE Institute Report 2018–2019 (Critical Thinking): among students with under 75% of credits, 70–90% of pieces scored 2 on each dimension (n = 30; small, rough guide only) |
| Typical near graduation | 2.35 | Massachusetts Department of Higher Education, Critical Thinking 2017 and 2019: four-year public institutions averaged 2.32–2.39 |

AAC&U's guidance places the two Milestone levels around the end of an associate degree, and movement from 3 toward 4 near the end of a bachelor's; it describes 4 as aspirational for many students. Multi-State Collaborative results also cluster at Milestone 2.

Limits: VALUE scores are ordinal, so the lines show above or below typical; they cannot be converted into percentiles. There are no public norms for school-age writers; comparing earlier work with early undergraduates is the stricter comparison. The lines apply to VALUE scores only. Change them in the config: `"rules": {"norms": [{"v": 2.0, "label": "...", "label_zh": "..."}]}`.

School marks from different systems (letter grades, percentages, different schools) cannot be compared directly. When charting them, break the line between systems rather than connecting across.

## Cross-model check (December 2026)

Question: does kmap depend on one model vendor?

Test: 38 texts that three Claude raters had already scored (argument, question, reflection, practical, creative). The same rubric prompt was given blind to other models through their ordinary chat apps, with memory off or logged out.

| Rater | Rank agreement with Claude (avg. of two Claude raters) | Mean score | SD | Same kind of text as Claude majority | Same register as Claude majority |
|---|---|---|---|---|---|
| Claude raters with each other | 0.60–0.69 | 2.21 | 0.30 | 31–33 / 38 (pairs) | |
| ChatGPT, logged-out default model | 0.56 | 2.07 | 0.33 | 26 / 38 | 35 / 38 |
| GPT-6.2, high reasoning | 0.61 | 2.05 | 0.41 | 24 / 38 | 34 / 38 |
| GPT-6.3 Astra, max reasoning | 0.65 | 2.00 | 0.43 | 24 / 38 | 27 / 38 |
| Gemini, low reasoning | 0.61 | 1.86 | 0.30 | 26 / 38 | 26 / 38 |
| Gemini, high reasoning | 0.75 | 2.05 | 0.56 | 27 / 38 | 20 / 38 |

Eight-rater panel (all of the above): each rater against the average of the other seven, 0.62 to 0.84 (Gemini high 0.84; both high-effort GPT models 0.80; Claude raters 0.62 to 0.78). No vendor is an outlier. No model differed from the Claude average by more than 1 point on more than one text.

Reading:
- Any of the three vendors can rate. Rank agreement across vendors is about as high as within Claude.
- Higher reasoning effort moved models toward the panel consensus and spread scores out more (Claude bunches near 2).
- Vendors draw the "written with care" line in different places (Gemini high called 18 texts casual that Claude called deliberate; those texts also had lower Claude scores, so it is a higher bar, not noise). Decide register by majority across vendors.
- The kind of text, which decides the rubric, is where models disagree most (24–27 of 38 against Claude). This step deserves the most attention.
- Recommended setup: one high-effort model from each of at least two vendors, scores averaged, register and kind by majority. Pooled panels of different model families reduce single-model bias (Verga et al. 2024, "Replacing Judges with Juries").
- Limits: one person's texts, n = 38, one run per model. Treat these numbers as a first check, not a benchmark.

## Skill decay

Each skill shows its most recent evidence. Cognitive skills with no new evidence for 6.5 months, and motor, artistic and practical skills (nodes marked `"decay": "slow"` in the tree) after 11 months, are flagged as unused for a while (based on Arthur et al. 1998 and later meta-analyses of skill retention). This is a flag only; the level is not lowered.

## Known biases and checks

Model raters show length bias, position bias and self-preference. After each run, a sensitivity check is recommended: remove the length effect from the scores, recompute, and see whether levels change.
