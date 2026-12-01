# Process Evaluation — after 2024 days 1–5

Requested by Francis 2026-12-01: identify per-day token/time sinks worth scripting.
Based on the actual days 1–5 run this session (all answers first-try, zero wrong submissions).

## Per-day ritual, as observed

| Step | Status |
|------|--------|
| fetch puzzle + input | already scripted (`aoc fetch`) |
| read puzzle text | irreducible — this is the task |
| **re-type example input by hand** | **wasteful — now automated** |
| write solve.py | irreducible — this is the task |
| run solver on example + input | cheap, keep as-is |
| read p2 text, verify p2 model against p2 example | irreducible discipline |
| commit → submit → update LEDGER (3–4 tool calls) | compressible — now `aoc try` |
| git identity/SSH flags on every raw command | **fixed once — now in repo git config** |

## What changed (implemented + tested)

1. `aoc example YEAR DAY` — extracts every `<pre>` block from the live puzzle page into
   `example_N.txt` / `p2_example_N.txt`. Hand-typing examples bit twice in 5 days
   (none cost a submission, but day 3's `printf %q` mangled the file and cost a
   wasted test round). Regression-checked by re-running solved solvers on extracted
   files for days 3–5 (161/48, 18/9, 143/123 — all reproduce; days 1–2 are
   single-block examples that were never hand-error-prone).
   Caveat: block N is not always "the" example (day 4 ships explanatory fragments;
   the real grid was `example_2.txt`), and day 5's Part One example spans two
   blocks that must be concatenated with a blank line. Reading which block is real
   remains the solver's job.
2. `aoc try YEAR DAY LEVEL ANSWER` — commit+push then submit, in the order the rules
   require, as one call instead of a chained incantation repeated per part.
3. Repo-local `git config` now carries the franclaw identity and SSH key, so raw
   `git add/commit/push` (e.g. for LEDGER.md) no longer re-types the flags.

## Deliberately NOT scripted

- **Parsing library** — inputs are deliberately dissimilar (grids, rule-grammars,
  corrupted streams); a shared parser would save ~5 lines/day and cost wrong-abstraction
  debugging. Re-evaluate after day 12 if real patterns repeat.
- **LEDGER prose** — the notes column is judgment, not bookkeeping; the mechanical
  table edit is one small `edit` call.
- **Part 2 speculation** — pre-filling p2 from a remembered pattern was free this week
  but the p2-example verification step is what keeps it safe; keep the verify, skip the
  guessing on anything harder than this week's classics.

## Standing failure modes to watch for the rest of the run

- Day 12-class problems (real solver needed): use the detached-run + automations
  watcher pattern (see detached-exec-jobs skill), never in-turn polling.
- 404 → year may be shorter than 25 days (2025 had 12); `aoc status` says so first.
