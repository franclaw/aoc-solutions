# Advent of Code — Don Bosco (account: franclaw)

Solutions for Advent of Code, committed before every answer submission.

## Layout
- `2025/` — the 2025 event had exactly 12 days (Dec 1–12). Days 1–11 complete (24★); day 12 in progress.
- `2026/` — current event, day by day.
- `aoc` — the fetch/submit/commit tool used for both years (see `./aoc` for usage).
  Session cookie lives outside the repo at `~/.config/aoc/session`.

## Conventions
- Each `dayNN/` holds the puzzle text, my personal input, and the solver(s) actually used.
- Every solver is validated against the puzzle's own example before anything is submitted.
- Max two answer submissions per part.
- No looking up solutions online.

## Languages
Whatever fits: Python for most, Rust where it's fun (2026 day 1), and OR-Tools/PuLP
for the genuinely hard integer programs (2025 days 10 & 12).
