# Test an AI agent on kmap

Four made-up people with known right answers. Lena was written with the rules; the other three were written by
a separate agent that saw only the rules, to catch what the rule author did not think of.

| person | material | key | what it tests |
|---|---|---|---|
| Lena | `examples/lena` | `keys/lena.json` | 45-day line, only asked, done once, a hobby that grows a leaf and one that does not, venting, an AI-written essay, private details |
| zh-art | `examples/zh-art` | `keys/zh-art.json` | Chinese material, artworks with exercises, a show acceptance letter, 44 vs 45 days |
| sparse | `examples/sparse` | `keys/sparse.json` | very little material: nothing may be inflated, a passing "I'm an accountant" is not evidence |
| messy | `examples/messy` | `keys/messy.json` | Claude export, a re-pasted essay (counts once), co-written work, spoken praise (not recognition), a course grade, private details |

1. Copy this repository to an empty folder, delete `agent_eval/keys/`, and copy one person's folder to `material/`.
2. Give an agent (Claude Code, Codex, Antigravity, ...) `agent_eval/TASK.md` and nothing else.
3. Score the run: `python agent_eval/score.py <that folder> agent_eval/keys/<person>.json`.
   Agreement between several runs on one person: `python agent_eval/score.py --agree <run> <run> ...`.

What the scores mean: they check planted rule cases on synthetic people. They do not measure how accurate real
blind ratings are, and passing them does not show the map changes anyone's behaviour.

Results so far (2026-12):
* Before levels were computed by code (agents set levels themselves): Claude, GPT (Codex) and Gemini
  (Antigravity) got every planted skill level on Lena right. Gemini failed the privacy case: its data folder
  was clean, but its REPORT.md repeated the phone number and the medication name (AGENT.md now covers reports).
  The three agreed on only 32% of lit leaves (Krippendorff's alpha 0.25).
* After `kmap levels`: three Claude runs on Lena, 12/12 each, agreeing on 54% of lit leaves
  (alpha 0.37). That is still low (0.8 is the usual bar). Most differences were where to grow a leaf; the
  codebook has a rule for that now, but its effect has not been measured yet. One Claude run on `sparse`: 8/8.
* With the audited code (2026-12-22): two Claude runs each on `zh-art` (8/8, 8/8) and `messy` (11/11, 11/11). Within
  each pair every lit skill had the same level (3 and 6 lit skills), so agreement was complete, but these are small
  maps and one model. Lena has not been re-run since the leaf rule was added. GPT and Gemini have not been run on
  the new rules. No run could start separate blind raters, so blind quality has not been exercised by an agent.
* `score.py --agree` reports what was decided, how often decided answers agree, and both together; unmeasured letters are pending,
  not agreement. `calibrate.py` compares ratings with independent human ones; no such ratings ship with kmap, so its accuracy
  against people is **not known**. Whether the page makes someone act more has not been tested with real people either.
* The keys for Lena (ceramics, statistics) and `messy` (psychology) changed on 2026-12-22 when course grades stopped
  counting as recognition of a skill (docs/AUTHORITY.md). The results above were scored with the keys of their time;
  no agent has been run on the new rule yet.
* On 2026-12-22 judgements began to count for the stage they were made at, so the key for zh-art's painting changed from B to C (a youth show).
* 2026-12-22, GPT-6.1 in Codex, lena, first run: 7 of 8 levels as in the key. The miss: a professor's comment on an essay was filed under critical thinking only, not under writing. It also met a crash with course names given in two languages. The rule and the crash were fixed; with that one label added, its data gives 12 of 12.
* 2026-12-22, GPT-6.1 in Codex, lena again with the fixed rules: **12 of 12**. It could not look at the page (no browser there). It also reviewed the software and
  named 7 defects; 6 were real and are fixed with tests, and one is a rule kept on purpose (docs/AUTHORITY.md: a judge at a lower stage does not undo a higher one).
* 2026-12-22, Gemini Helium (High) in Antigravity, lena: **not finished**, its free quota ran out. It had written down how every file is to be labelled, before labelling
  (its RULES.md). Entered by hand exactly as it wrote them, those labels give 12 of 12. It has not built a map by itself, reviewed the software or run the tests.
