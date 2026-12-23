# For an AI agent: turn someone's material into their knowledge map

You are given kmap and a pile of one person's material. Produce the data folder described in
[DATA.md](DATA.md), check it, and build the page. The page shell is fixed; the person's tree, wording and
everything they see come from what you write. Work in the person's language and write both `zh/` and `en/`
(same data, translated).

**The split.** You do the parts that need judgement: reading, labelling each piece of evidence, growing the
tree, getting works blind-rated, writing the words. kmap does the arithmetic: `python -m kmap levels` turns
your labelled records into every level, timeline, "+" and "quality pending" mark. Do not set levels by hand.
This is what makes two agents, or two runs, give the same map for the same labels.

The rules were worked out on a real person's two years of chats, school records and art. Follow them as
written. If you need to change one, write the change down before you label anything (step 4).

## 1. Take in everything

Accept any of: chat exports (ChatGPT, Claude), notes and drafts, finished writing, photos of art and objects,
transcripts and report cards, LMS exports (Classroom, Canvas), teacher comments, admission or award letters,
official score reports. Read every file; do not sample.

## 2. Label records (`records.jsonl`)

Write one record per unit of evidence (a conversation turn or passage, a piece of writing, one work, one graded
item, one letter) to `records.jsonl` at the top of the data folder. Fields (DATA.md has the format):

| field | value | how to decide |
|---|---|---|
| `date` | `YYYY-MM-DD` | when it was made, not when exported |
| `skills` | leaf names (in the language of your `en/` tree) | the codebook below |
| `type` | `ask`, `argue`, `read`, `create`, `reflect`, `do` | `ask` only asks or plans; `do` / `create` / `argue` / `read` show the person doing it; `reflect` is about themselves. A plan, a how-to question, shopping for a tool or a book list is `ask`, even when it is long and detailed |
| `own` | `own`, `co`, `ai`, `quoted`, `unknown` | `quoted` for somebody else's text pasted in; if a message mixes a pasted text with the person's own words, make the record from their own words only. `unknown` when you cannot tell. `ai` when the person says or the text shows that an AI wrote it; `co` when both wrote it |
| `register` | `careful`, `casual`, `venting`, `exercise` | `venting` is mainly emotion; it never counts as doing and never lowers a level |
| `outside` | `null` or `{"kind": ..., "by": ...}` | only **written** judgement of this person's own work by someone qualified: `admission`, `publication`, `exhibition` (juried show or prize; date it by the letter, `type` `create`), `comment` (`type` `create` for a comment on a work, `do` for one on a performance; add `"verdict"`: `meets` when it says the work is good for its level, `mixed`, or `below`; and `"stage"`, the level of the course or selection it was judged at: `lower`, `upper` for grades 10 to 12, `college` also for AP, `graduate`; for a show, a prize or a publication ask who it selects from: school or youth entries `upper`, open to working adults or university level `college`), `grade` (a course result: add `"stage"`: `lower`, `upper`, `college`, `graduate`, and `"passed": false` if it was not passed; one record per course). Exam and certificate results go to `standards.json`. Spoken praise and a "handed in" mark are not judgements. See AUTHORITY.md. Read the teacher comments in school reports too: a sentence counts only if it names a piece of work and praises it beyond the course's expectation ([AUTHORITY.md](AUTHORITY.md)) |
| `excerpt`, `excerpt_zh` | a short quote or summary in each language | never for private records (no `title` either) |
| `private` | `true` to hide | evidence of a skill that the person would not want shown word for word (venting, a family conflict). A record whose content is health or contact details is not hidden but left out, see below |

Leave out entirely: ID numbers, account numbers, phone numbers, health details, medication names, anything about
other people that they did not put in a work. **These never appear anywhere you write, including your report**:
say "left out a record with health and contact details", not the details.

### Codebook: which skills a record shows

These rules exist because agents that read the same record without them put it under different skills.

1. **One subject, the most specific leaf.** Map a record to the leaf that is its subject. Use a second leaf
   only when the record plainly shows a second, separate skill (a written argument about music theory shows
   both). Never more than three.
2. **Practical work stays with its craft.** Testing, adjusting and fixing inside a practice (tuning a guitar
   setup, testing wood finishes, changing a recipe) is that practice's leaf, not Inquiry, Problem solving or
   Creative thinking. The thinking leaves are for records whose main content is the reasoning itself: an
   argument, an analysis, an essay.
3. **A course grade goes to the course's subject.** One leaf, one record per course: the subject the course teaches (a writing course
   goes to Written communication, an intro woodworking course to the woodworking leaf).
4. **A written comment goes to what it judges.** Map it only to the skills the comment explicitly evaluates. A comment on an essay or a story always includes the
   writing leaf, and also `Critical thinking` when it judges the argument (thesis, objections, evidence).
5. **Questions go to what they ask about**, typed `ask`.
6. **AI-written work** keeps its real type (`create`, `argue`) with `own: "ai"`. It can show doing once (D),
   never a repeat and never recognition.

7. **A moral argument shows Ethical reasoning too.** An argument whose question is what someone ought to do
   or who is responsible maps to Critical thinking and Ethical reasoning.
8. **A passing self-description is not evidence.** "I'm a nurse" said in passing is not a record of nursing.
   It becomes evidence only when the person shows or discusses doing it.
9. **Exercises count as doing.** An ungraded exercise or study shows doing (it can make D and C), but is never
   rated for quality. Co-written work also counts as the person's own doing.
10. **A letter or a comment is its own record, about a work.** It decides a level; it never counts as something the person
    did, so it needs no `practice` id. `outside.by` may be `{"en": ..., "zh": ...}`.
10b. **A finished essay goes to its reasoning and its subject**: an argument shows Critical thinking (and Ethical reasoning, rule 7);
    add Written communication only for stories, letters and private writing, or when a comment judges the writing.
    An AI-written essay goes to the subject it is about.
10c. **When two sources give two dates for one thing, use the earlier.** Use the dates as the export gives them; do not shift time zones.
10d. **A question the assistant already answered** is an open thread only if the person kept working on it or said it was not settled.
10. **A duplicate is one record.** The same text pasted twice, or a chat request and the essay it produced, is
    one record, dated when it was first made.
11. **One event, one `practice` id.** Five photos of one pot, or a test described in three messages, share a `practice` id.
12. **Media of one craft are one practice** (drawing and painting, wheel and hand-built ceramics) until each has
    enough records for a leaf of its own (section 3).
13. **`exercise` is for work made to practise** (a study, a drill, a class exercise). A note about a training
    session or a study session is `careful` or `casual` by how it is written; the level is the same either way.

Example (not from any test material): "Re-glued the loose fret on my guitar, then tested three string gauges
and wrote down which buzzed" → skills: the guitar leaf only; type `do`; register `careful`.
"My teacher wrote 'clear thesis, weak evidence' on my essay about tariffs" → skills: Written communication
(and Critical thinking only if the comment judges the argument); `outside: {"kind": "comment", "by": "teacher", "verdict": "mixed"}`.

## 3. Grow the tree

Start from `kmap/data/default_tree.json` (standard fields of study, thinking, body, language, art). That
skeleton stays fixed so maps stay comparable. Grow the fine branches from the records:

* **grow a leaf whenever a specific practice or subject has at least 3 non-venting records across at least 2
  different calendar months** and the default leaf it falls under is broader (ceramics under Handicrafts,
  bouldering under Sports, Japanese under Language acquisition). This is not optional: every agent must make
  the same choice for the same records. Name it with the person's own word for it, put it in the same branch
  as the broader leaf, and give it `alias` entries for other names;
* with fewer records, map them to the broader default leaf and add the person's word as an `alias` there;
* when you add a leaf, **move** its records to it: the broader leaf keeps only records the new leaf does not
  cover. One record is never counted under both;
* merge leaves that mean the same thing; never rename a leaf that already has a timeline, add `alias` instead;
* write the tree in the person's words for leaves they named themselves. Give **every leaf an `id`** that is
  the same in `zh/` and `en/` (the English name works); kmap pairs the two languages by it, so their order may
  differ. Records name skills by their `en/` names.

### Dates

* `tnow` (the date the map describes) is the date of the newest record, unless the material says what today is.
* A month's level uses every record up to the last day of that month.
* A favourable written judgement shows that the work meets the stage it was judged at (`upper` C, `college` B), even with no earlier record of doing.

## 4. Write the rules down first

Before any label or rating, write the rubric, the raters and any change to these rules into `RULES.md` in the data folder. A rule
changed after seeing scores must be marked as such on the page.

## 5. Quality, blind (`ratings.json`)

* Rate only careful, own or co-written, finished works. Pick the rubric by the kind of work: AAC&U VALUE
  Critical Thinking for arguments, Reading for close reading, Written Communication for stories, poems and
  private writing (scale 1 to 4). **Never rate visual work**
  (drawings, paintings, sculpture, installation, design, photographs): give the record `kind: "image"` and leave its quality to outside
  results. A score from outside goes in with `"source": "outside"`, for the work it was given to.
* At least two raters that do not see each other, the old scores, the level, the author's labels or the
  teacher's comments. Give them only the work and the rubric. As an AI agent, start each rater as a fresh,
  separate context (a subagent or a new session). If you cannot start separate raters at all, do not rate
  yourself: write no ratings; every skill without an exam or a qualified comment stays "not measured". Say so in the report.
* Write each work with every rater's score to `ratings.json` (DATA.md). kmap drops works where raters
  disagree too much (2 or more on one VALUE row, 0.5 on the row average, more than half a point on a single overall score, more than 1 on AP), counts each work once
  (give re-ratings the same `work` id), never averages VALUE and AP works together (artworks decide once there
  are 3 of them, otherwise written works), weights recent work more, takes the weighted mean minus one standard
  error (a cautious estimate, not a 95% bound) and turns it into a letter (VALUE: 3.5 A, 2.5 B, 1.5 C, 1.0 D; AP: 4.5 B,
  3.5 C, 2.5 D, 1.5 E). Fewer than 3 kept works means **quality pending**: the letter only says how often it was done and the page marks
  it "not measured". With 3 or more, the measured level is the level even if nobody commented on the work. Co-written works count at most C. AI-written works are never rated.
* **Argumentative essays in English: place them among graded essays** (`kmap bench`, DATA.md). Start every judge as a fresh, separate context that sees only
  its own folder. If the judges fail the test, say so and leave the essays unplaced. The position decides over a teacher's mark and a rubric score.
* Give a written judgement a `verdict` and a `stage`, never a letter; kmap decides what follows (AUTHORITY.md) and shows what each source said.

## 5b. Skills with their own scale (`standards.json`)

Leaves whose skill has a scale of its own (languages, sports, music) carry `"scale": "own"` in the tree; give it to leaves you grow
under them, so the page says "take a test" and not "hand in pieces". Languages, music grades, ratings and the like: write the result to `standards.json` (DATA.md) instead of
rating works. Say honestly what it rests on: `official`, `school`, `indicator` or `estimate`.

## 6. Build everything (`kmap views`)

You hand in labels; kmap does the rest. Put in `zh/kd.json` and `en/kd.json` **only** `{"tree": ..., "tnow": "YYYY-MM-DD"}` (and `site.txt` if you need it, section 7) (DATA.md,
tree nodes: name `n`, `k` for children, `dom` on the node that starts a field, `t: "leaf"` and `id` on leaves), then run

```
python -m kmap views --data mydata
```

It computes every level and timeline and writes **every** view: Who I am, combinations, the grade axis, the future layer,
next steps, cards and the default plan, in both languages. The same labels give the same site whoever made them, so **do not
write or edit any of those files by hand**, and do not write your own exporter: `check` refuses computed fields that differ.
Run it again after any change. A and S are never computed: they need a body of work or an official result.

To make the views richer, give records these optional fields (DATA.md): `title`, `title_zh`; `kind: "image"` with `status` for a
photographed work; and on a course result `kind: "grade"` with `pct` or `letter`, `level` (e.g. `Grade 11`), `course`, `item`, `task`.
If the school uses another letter scale, put it in `views.json` as `grade_scale`. Goal directions (`directions`) also go in
`views.json`, only if the person stated them.

## 7. What you may still write

* `site.txt` (DATA.md): the wording of a text hook, when the default is not true for this person.
* The files of section 7b. Nothing else on the page is written by hand.

## 7b. Goals, open threads, labels (DATA.md has the format)

* `goals.json`: only goals the person stated. Set `current` only if they said which one matters now; never choose for them.
  `needs` lists the skills the goal really uses, at the level it really needs. Write a `step` only when the material supports it:
  what to do, why this and not something else, what each outcome would mean, when to stop. If old feedback already answers the
  question, say so instead of asking for another test.
* `threads.json`: work that stopped with a question open. Quote the actual question, what was tried, and what can be used as it is.
  At most 5, newest first. Nothing open: leave the file out.
* `traits.json`: how the person works, only when it can be proved wrong: name the scope, the records for it, **the records against
  it (look for them)**, and those that do not tell. Asking, quoting, arguing against and agreeing are different things. No
  personality type and no political position unless the person stated it themselves.
* `refs.json`: published, openly readable samples with a score or a teacher's comment. Check that every link exists.

## 8. Check and build

```
python -m kmap views --data mydata
python -m kmap check --data mydata
python -m kmap page --data mydata --out site
```

`check` recomputes everything from the records and refuses the data if anything shown differs. Fix every problem it reports in
the **records**, not in the output. Then open the page and look at each view, in both languages. It loads d3, three.js
and fonts from cdn.jsdelivr.net; with no internet the 3D views stay empty, so say in the report that you could not look at them. To test an agent against known
answers, see `agent_eval/` in the repository (it may have been removed from your copy so that you cannot see the answers).
