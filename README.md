# kmap

**English** | [中文](README.zh-CN.md)

> A time-lapse map of how your mind grows.

![The map of an invented person (the demo in examples/demo; the scores are made up)](docs/map-en.jpg)

<p><img src="docs/mytree-en.jpg" width="49%" alt="My tree"> <img src="docs/whoami-en.jpg" width="49%" alt="Who I am"></p>

*Screenshots: an invented person, built from the demo in `examples/demo`. No real person's data is in this repository.*

kmap reads the traces you already leave behind (conversations with AI, notes, drafts, finished work, marks) and turns them into a map of what you can do and how that changed, month by month. It is built for self-formation, not for school: the German idea of *Bildung*, shaping yourself over time, is closer to the point than "studying".

It is a tool. It comes with no opinions about what you should care about. You bring your data and, if you like, your own map of skills.

## Background

Most people cannot answer three simple questions about themselves with evidence: *What can I actually do? Is it getting better? Compared with whom?* Memory flatters, and a single grade or test is one snapshot.

kmap answers from your own record:

- **Evidence, not impressions.** Every level links back to the pieces it came from.
- **Change over time.** Each month is judged only on what existed by then, with recent work weighted more. Old weak work does not drag down who you are now.
- **Fair comparisons.** Scores are placed next to what is typical for a stage (for example, early undergraduate), so "2 out of 4" reads as what it is: a normal level, not half marks.
- **Honest limits.** When there is not enough evidence, it says so instead of guessing.

## What you get


A self-contained web page, in one of two styles (set `"style"` in the config):

- **`3d`** (default): a glowing 3D map with two trees. The knowledge tree on the left lists every field and habit of mind; your tree on the right combines the skills you have lit. Fields glow as regions, brighter points with more rings are higher levels, and the time bar replays how it grew. Two pages are written, one per language (`index.html` in `"lang"`, plus `index.en.html` or `index.zh.html`), each fully in its own language with a link to the other. Names the built-in list does not cover are translated once by your first rater and cached in `work/`. A plain `simple.html` is written beside them.

  The 3D page has four tabs and a future layer, all computed from your records and the rater labels:
  - **Knowledge tree / My tree**: the map itself, with a time bar that replays the past and projects 12 months ahead by your plan. Without `"plan"` in the config a simple default plan is made from your strongest skills; the hours and weeks in it are rules of thumb and the page says so.
  - **Who I am**: level and XP, attributes per field, your career chain (the six kinds of records: question, argument, reading, making, reflection, practice), negative states, next steps, a growth path by half-year, thinking scores against two published reference lines, coordinates between two ends (thinking and doing, own work and AI, casual and careful, taking in and putting out, focused and spread), your strongest line, what you keep coming back to but have not made, and a 3D map of roads ahead.
  - **Works**: your finished work in two kinds, with a physical form (art) and without one (writing), each with its date, materials, size, outside score, comments and full text ([works.json](docs/DATA.md)). Skills and works link both ways. In the desktop app you add them, choose the cover, and remove or put back pictures and whole works.
  - **Grade axis**: an overview (average school grade per level and month, average ability estimate against the college reference band) and a detail view (ability lines on one ruler above, a transcript grid of letter grades by level below), plus subject comparison and growth. Work scores appear if you add art.
  - **Future layer** (key F): which skills are likely to come back or appear within a year, back-tested on your own history. It needs more than 19 months of records; with less, it says so and gives no numbers.
- **`simple`**: a flat page with the skill tree on the left and details on the right.

Both pages include:

- every level can be questioned: the card shows the latest and the best work, how firmly the level is held, what the level looks like on the official scale, and what is missing;
- **what a level means outside**: an essay can be placed, blind, among real essays other people already graded (school essays scored 1 to 6 and A papers from a university); a teacher's praise counts for the stage it was given at, not as an automatic B ([docs/AUTHORITY.md](docs/AUTHORITY.md));
- (3D page) your goal, chosen by you: the gaps and what causes each, ways to get there to choose from, the next step, and six questions after each try; change the goal and only the advice changes;
- (3D page) where you stopped: the open question, what you tried, what is ready to use;
- (3D page) labels with evidence for, against and unknown; corrections that update everything at once and keep the original;
- a tree of skills, each with a level: **E** touched → **D** did it → **C** skilled → **B** advanced (both from rated work, an exam or a qualified judge; "not measured" when only repetition is known) → **A** a body of work → **S** peer level;
- a time slider to watch the tree grow;
- for each skill: why it is lit (or not), the most recent evidence, a flag when it has not been used for a while, and the pieces that were scored;
- a place for your own rating, so you can see where you over- or under-estimate yourself;
- growth curves by area, with stage reference lines;
- English and Chinese, switchable on the page.

## Install

```bash
git clone https://github.com/zunsch/kmap-open && cd kmap-open
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...   # or another provider, see below
```

Python 3.10 or newer.

## As a program

`kmap.pyw` opens your map in its own window, like any other program. It needs only Python 3.10 or newer: no account, no AI, no internet.

1. Put your data folder beside it and call it `mydata`, or double-click `kmap.pyw` and choose the folder once.
2. **Write** (beside the title) adds a record, chooses a goal and a way to get there, notes what happened after a try, or corrects a record. Levels, summaries and the page are worked out again at once. If something is wrong, nothing is changed and the window says why.
3. Files changed by hand, by an AI or by a sync are picked up while the window is open. Copies of what you changed are kept in `mydata/history/`.

From a terminal: `python -m kmap app --data mydata`. The data are plain text files (JSON, one record per line), described in [docs/DATA.md](docs/DATA.md); any editor or program can read them. Notes from Obsidian are read as input (`notes`); the database itself is this folder, not the vault. A new record moves a level only after the work has been rated, compared or judged.

## Two ways to make your map

The page is a fixed shell; everything on it comes from one data folder ([docs/DATA.md](docs/DATA.md)).

1. **Automatic:** `python -m kmap run` reads your exports, has rating models score them, and writes the folder and the page.
2. **With an AI agent:** give an agent (Claude Code, Codex and the like) this repository and all of your material: chats, writing, photos of work, transcripts, teacher comments, letters. It follows [docs/AGENT.md](docs/AGENT.md): keeps the fixed skeleton of the tree, grows the fine branches from your own material, and labels the evidence. `python -m kmap views --data <folder>` then builds every level and view from the labels, so two agents with the same labels get the same site; then it runs `python -m kmap page --data <folder>`.

Either way the same checks run (`python -m kmap check --data <folder>`), so the page cannot show a level that breaks the rules. Your site is this shell plus your data folder.

## Usage

Try it free first. The demo uses synthetic data and `mock` raters (random scores, only to check that everything runs):

```bash
python -m kmap run --config examples/demo/kmap.json
# open examples/demo/site/index.html
```

Then write your own `kmap.json`:

```json
{
  "inputs": [
    {"type": "chatgpt", "path": "exports/chatgpt.zip"},
    {"type": "claude",  "path": "exports/claude.zip"},
    {"type": "notes",   "path": "exports/notes"},
    {"type": "art",     "path": "exports/works"},
    {"type": "grades",  "path": "exports/grades.csv"}
  ],
  "raters": "anthropic:claude-opus-5-5,anthropic:claude-sonnet-5-5,anthropic:claude-haiku-5-5",
  "out": "site/index.html",
  "lang": "en",
  "style": "3d"
}
```

```bash
python -m kmap run --config kmap.json
```

Each step is cached in `work/`. If a run stops, run it again and it picks up where it left off. When you have new data, add the export and run again.

### Inputs

| Source | How to get it | `type` |
|---|---|---|
| ChatGPT | Settings → Data controls → Export | `chatgpt` |
| Claude | Settings → Privacy → Export data | `claude` |
| Notes, journals, drafts (Obsidian, Notion, Google Docs…) | A folder of `.md` / `.txt` files | `notes` |
| Photos of finished work | A folder; optional `art.csv` with `file,date,title,status` | `art` |
| Marks and grades | CSV: `date,course,item,score,max,skills[,level,letter]`. `level` is the course level (e.g. `Grade 9`, `College Year 1`; without the word college or university a course counts as upper secondary): the grade axis groups and compares within a level. `letter` is the letter grade on the transcript; without it the letter comes from `grade_scale` in the config (default: the British Columbia, Canada scale) | `grades` |
| Outside recognition (awards, acceptances, official scores) | `rules.external` in the config, each with the `stage` it was judged at | config |

Only your side of a conversation is read, never the AI's replies.

### Your own map

The default map has two parts, both from published classifications:

- **Habits of mind**: the 16 outcomes of the AAC&U VALUE rubrics (critical thinking, creative thinking, reading, written communication and so on);
- **Fields**: UNESCO's ISCED-F 2013 fields of education and training.

Replace it with your own tree by pointing `"tree"` at a JSON file with the same shape as `kmap/data/default_tree.json`.

### Providers

Raters are `provider:model` pairs:

| Provider | What you need | Example |
|---|---|---|
| `anthropic` | an Anthropic API key (`ANTHROPIC_API_KEY`) | `anthropic:claude-sonnet-5-5` |
| `openai` | an API key (`OPENAI_API_KEY`); any OpenAI-compatible endpoint via `OPENAI_BASE_URL`, including Gemini's | `openai:<model>` |
| `codex` | a ChatGPT plan, no API key: install the Codex CLI (`npm i -g @openai/codex`) and run `codex` once to sign in. Usage counts toward your plan's Codex limits | `codex:default` |
| `ollama` | a local model running in Ollama | `ollama:<model>` |
| `mock` | nothing (random scores, for testing) | `mock:a` |

Mixing vendors is recommended; see the cross-model check in [METHOD.md](METHOD.md). For `codex`, reasoning effort defaults to high (`KMAP_CODEX_EFFORT`).

## How it works

1. **Read** your exports into one list of dated records.
2. **Map** each record to the skills it shows.
3. **Rate**: several models score each piece independently and blind, on published rubrics. They also judge whether the piece was written with care, and whether you actually *made or did* something or only thought about it.
4. **Merge**: majority vote; pieces where raters disagree too much are dropped.
5. **Estimate** a level per skill per month, capped by the kind of evidence available.
6. **Build** the page.

Full rules, sources and the reasoning behind them: [METHOD.md](METHOD.md).

## Limits

- The scoring is done by language models, not people. They have known biases (for example, longer texts score higher). Several models, blind rating and sensitivity checks reduce this; they do not remove it.
- How you write in a chat is not the same as how you perform under test conditions. To check, take an outside test with published norms.
- Stage reference lines come from small published samples and cannot be turned into percentiles.
- Your data is sent only to the raters you choose; see [SECURITY.md](SECURITY.md) for exactly where it goes.
- Your exports and the page it builds are private. Excerpts are off by default (`show_excerpts`); course names from your grade file are shown either way; if you turn them on, do not share the page.
- Not checked yet: macOS (it is tested on Linux, and used on Windows 11), use by anybody other than its author, and how close the ratings come to those of human judges. Test runs by AI agents are on made-up people; see [agent_eval](agent_eval/README.md).

## How it was made

The method (rubrics, time-aware estimation, the "did it" levels, stage reference lines, the cross-model check) was designed and checked by the author. Much of the code was written with AI assistance and then tested on real data.

## Checks

`python -m pytest -q tests` checks that every view of the page agrees with the one place each number is computed (level, XP, lit count, attributes, work direction) at several points on the timeline, that the English page has no Chinese left, and that no dates from one person's data are hard-coded in the page. The browser check needs Playwright; set `KMAP_LIBS` to a local `node_modules` folder if the CDN is unreachable.

## License

[MIT](LICENSE)
