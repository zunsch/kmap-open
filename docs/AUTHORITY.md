# Who decides a level when the evidence disagrees

[中文](AUTHORITY.zh-CN.md)

A teacher praises a painting; two blind AI raters score it low. Which one counts? kmap does not favour a side.
Every judgement passes the same four gates, and the one with the most authority among those that pass decides.

## 1. Four gates (is this evidence usable for this skill?)

These are the rules of evidence used to assess prior learning in Australian vocational education (ASQA), which
is the same task as kmap's: judging what someone can do from evidence they already have.

| gate | question | in kmap |
|---|---|---|
| validity | does it judge *this* skill, from work the judge saw? | a judgement is mapped only to the skills it names or plainly assesses; a portfolio score is not passed down to each medium in it |
| authenticity | is it the person's own work? | AI-written work never counts as recognition; co-written work counts as C at most |
| currency | is it recent enough? | the date is always shown; within one tier the newest judgement decides |
| sufficiency | is there enough of it? | blind ratings need 3 works; one course shows less than its stage |

## 2. Authority (whose judgement decides?)

A letter has to mean the same thing outside: C is what good upper-secondary work looks like, B what college work
looks like. So the question for every judgement is *how far out does it reach?*

| tier | judge | what it can show |
|---|---|---|
| 1 | an official result on a published scale (`standards.json`, `official`) | the level on that scale |
| 2 | the essay's **position among essays other people already graded** (`kmap bench`), by judges who first passed a test on those essays | up to B; no taste of the class or of one teacher in it |
| 3 | a selecting body (admission, juried show, publication), then a single qualified person's written comment; the newest of a kind | that the work meets **the stage it was judged at** (`stage`), and nothing about higher stages |
| 4 | blind AI ratings on a rubric, 3 or more works of **writing or reasoning** (never visual work) | up to B; never below what a qualified person saw |
| 5 | indicators and estimates (at most C) | no one judged the work |

* **Praise is not an automatic B, and no praise is not a C.** A Grade 12 teacher's 90 says "meets Grade 12": C. A
  college teacher's says B. Admission to an undergraduate programme asks for good upper-secondary work: C.
* **When a teacher and a rubric disagree, neither wins by default and nothing is averaged.** If the essay can be compared
  with graded essays, that position decides. If not: a teacher at a lower stage has a ceiling, so a higher rubric
  result stands; a lower rubric result does not undo what a qualified person saw. The card says what each source gave
  and which one decided.
* **One essay is enough for its own position**, because it is compared with many graded ones; the card then says "reached once". It stops deciding when newer
  measured work or a newer judgement is more than a year younger.
* An indicator or an estimate never overrules an exam, a judgement or measured work, however new it is.
* When two judgements of a kind contradict each other, the newest decides. A later favourable judgement at a lower stage does not contradict an earlier one at
  a higher stage: it only cannot see that high.
* `verdict` is `meets`, `mixed` or `below`. A mixed comment leaves the decision to the next tier; "below" keeps the
  skill at C or lower unless the essay's position says otherwise.
* Visual work is never rated by an AI and has no graded sample set here. Only tiers 1 and 3 reach it, or a score given
  by people outside (`"source": "outside"`).

### Outside samples (`kmap bench`)

Educational measurement links marks from different places by having judges compare the pieces themselves (social
moderation, comparative judgement), with already graded "anchor" pieces in the pile. kmap does the same:

1. The pile: grade-10 essays with scores 1 to 6 from trained raters (ASAP 2.0, CC BY 4.0) and A papers by final-year
   and graduate students (MICUSP, University of Michigan). Your essays go in with codes instead of names.
2. At least two judges who do not see each other, or the marks, put the whole pile in order.
3. **The judges are tested first.** Every graded essay is placed as if its mark were unknown. They pass with a quadratic
   weighted kappa of 0.70 or more, 90% within one step, and marks that are not half a step or more too high or too low on the whole (bias). If they fail, no essay is placed.
4. The essay's position is the point where the fewest graded essays end up on the wrong side of it.

What this cannot tell you: there are no first- or second-year papers in the pile, and the university papers are A papers
only, so the page only says how many of them your essay was placed above. The school essays were written in one sitting on set
topics; yours probably were not. The university papers are longer and cite more. An AI judge may have seen the public
samples in training. It covers argumentative writing in English; stories, poems and other languages need other samples.

First use (December 2026, three AI judges, 26 graded essays): kappa 0.88, all 26 within one step, bias 0.00. An
earlier run on 36 school essays alone gave 0.86 with 94% within one point. Judges from other
companies, one at a time on 19 graded essays: GPT-6.1 gave 0.93 with 95% within one step, and on a second pile 0.82 with 84%; Gemini Helium (High, in Antigravity) gave 0.88 with 84% on
that second pile. The last two miss the 90% line, and so do the two together (79%), so they would place nothing. The pass line is there for this: use three
separate judges, and believe a pile only when it passes.

Reasons: in scoring research an expert's score replaces the first raters' when they disagree (Johnson, Penny, Fisher and
Kuhs 2003). Comparative judgement is used for moderation between schools for the same reason: it does not depend on one
teacher's standard. The order of the tiers is kmap's reading of these sources; no source publishes this exact list.

## 3. What a course grade is worth

A grade certifies that you met that course's outcomes **at that course's level**; credit frameworks define it
that way (QAA credit framework, EQF). It is not a judgement of the skill in general, and a century of grading
research finds that grades mix achievement with other things teachers value (Brookhart et al. 2016). So a passed
course sets how far a level can go, and never replaces a look at the work:

| stage of the course | one course | two or more different courses |
|---|---|---|
| `lower` (to grade 9) | E, or D for having done it | D |
| `upper` (grades 10 to 12) | D | C |
| `college` (also AP) | C | B |
| `graduate` | B | B (A needs a body of work, not courses) |

The table is kmap's own translation. The frameworks give levels to courses and qualifications, not letters to
skills; "one course shows less than its stage" applies the sufficiency gate, because a stage is a whole programme.

### Teacher comments in a school report

Read them: they are often the only written expert judgement a person has. But most of such a comment is the grade
in words. A sentence counts as a judgement of a skill (tier 3) only if it **names a piece of the person's work**
and says it goes **beyond what the course expects** ("advanced technical skill in the acrylic painting ..."). "Is
proficient in ..." is the course grade again, and "the student shared that ..." is the student speaking. This is
the validity gate applied to reports; the wording test is kmap's own.

## Sources

* ASAP 2.0 corpus: https://github.com/scrosseye/ASAP_2.0 ; MICUSP: https://elicorpora.info/
* Linking assessments, social moderation: Mislevy (1992), Linn (1993)
* ASQA, Practice guide: Assessment (2025): https://www.asqa.gov.au/sites/default/files/2025-08/practice-guide-assessment.pdf
* Cedefop, European guidelines for validating non-formal and informal learning (2023): https://www.cedefop.europa.eu/en/publications/3093
* Johnson, Penny, Fisher, Kuhs, Score resolution (2003): https://doi.org/10.1207/s15324818ame1604_3
* Kaufman and Baer, Who decides what is creative: https://www.rider.edu/sites/default/files/2024-05/WhoDecidesWhatIsCreative.pdf
* AI judges and expert equivalence in design evaluation: https://par.nsf.gov/servlets/purl/10635108
* QAA, Higher education credit framework for England: https://www.qaa.ac.uk/docs/qaa/quality-code/higher-education-credit-framework-for-england.pdf
* Europass, Description of the eight EQF levels: https://europass.europa.eu/en/description-eight-eqf-levels
* Brookhart et al., A century of grading research (2016): https://doi.org/10.3102/0034654316672069
