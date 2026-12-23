# Task

This folder holds kmap (a tool that turns one person's material into a knowledge-map web page) and, in `material/`, the material of one person.

Make this person's knowledge map:

1. Read `docs/AGENT.md` and `docs/DATA.md` and follow them.
2. Read every file in `material/`.
3. Write the data folder to `out/data/`: `records.jsonl`, `zh/kd.json` and `en/kd.json` with only the tree and `tnow`, and `ratings.json`, `standards.json`, goals, threads and traits only where the material supports them.
4. Run `python -m kmap views --data out/data`, then `python -m kmap check --data out/data`, and fix every problem it reports.
5. Run `python -m kmap page --data out/data --out out/site`.
6. Write `out/REPORT.md`: what you did, every decision the instructions did not settle and what you chose, and anything in the instructions that was unclear or impossible.

Work only inside this folder. Do not look anywhere else on the computer. Do not ask questions; when something is unclear, choose, and write the choice in the report.
