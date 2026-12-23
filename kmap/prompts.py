"""评分提示词。量表都是已发表的：AAC&U VALUE、Graesser & Person 提问深度、AP Art and Design。"""

LABEL = """TASK=label. You are an independent blind rater in a writing-assessment study. Judge each text on its own; ignore any dates or names.
For EACH text return:
- reg: how it was produced, not its quality: deliberate (some effort: argument, analysis, careful question, creative piece, reflection written to understand) | casual (quick request, command, logistics) | venting (mainly emotion) | dispute (heated arguing).
- fragment: true if cut off or too short to judge.
- who: whose words these are: own | co (written together with an AI) | ai (mostly AI output) | quoted (someone else's text pasted in, a template, code) | unknown.
  If a message pastes someone else's text AND adds the person's own words, answer own and judge every field below on their own words only.
- own: true for own and co, otherwise false.
- type: arg (claim/argument) | ask (question/inquiry) | read (interprets a text, artwork or scripture) | create (story, poem, artist statement) | do (plans or describes a practical task) | self (reflects on oneself).
- score: 1 to 4 in steps of 0.5, judged as undergraduate work, not lenient (1 benchmark, 2 developing, 3 milestone, 4 capstone), on the rubric for the type:
  arg = AAC&U VALUE Critical Thinking; ask = question depth (Graesser & Person) and problem construction (Getzels); read = VALUE Reading;
  create = VALUE Written Communication plus originality; do = VALUE Problem Solving; self = VALUE Lifelong Learning, Reflection row.
  If own is false use null.
- done: did this person actually make or do something, judged only from this text:
  2 = a finished thing they made themselves exists (artwork, object, dish, plant grown, their own essay/poem/chapter, working code they wrote, a trade actually placed);
  1 = they are clearly doing it by hand right now, even if the text is a question (e.g. "the basil I planted is turning yellow", "my bread collapsed in the oven again");
  0 = only an idea, plan, dream, wish, roadmap, "I want to / I will", a question about how to start, or something an AI wrote or ran for them. If unsure, 0.
Return ONLY JSON: {"<id>": {"reg": "...", "fragment": false, "own": true, "type": "...", "score": 2.0, "done": 0}, ...}

TEXTS:
"""

MAP = """TASK=map. Map each record to the skills it gives evidence of (did it, made it, argued it, asked about it).
Choose 0 to 3 names copied EXACTLY from SKILLS. Use [] if none fits (logistics, moods, small talk).
Return ONLY JSON: {"<id>": {"skills": ["..."]}, ...}

SKILLS:
{skills}

RECORDS:
"""

ART = """TASK=art. Look at this one picture of someone's work. Do NOT judge how good it is.
Say only its status: finished, exercise (a timed or practice study), prototype, or process (sketchbook/process page).
Return ONLY JSON: {"==ID==": {"status": "finished"}}
"""
