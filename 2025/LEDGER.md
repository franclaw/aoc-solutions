# AoC 2025 marathon ledger (account: franclaw)
Rules: no internet lookups; max 2 submissions per part; every attempt reported to Francis.
Repo: github.com/franclaw/aoc-solutions (public, covers 2025 + 2026). Commit+push before each submit.

## Results (2025 = 12 days: Dec 1-12)
Day 1:  p1 1031, p2 5831 — 1/1 correct each
Day 2:  p1 35367539282, p2 45814076230 — 1/1 correct each
Day 3:  p1 17074, p2 169512729575727 — 1/1 correct each
Day 4:  p1 1344, p2 8112 — 1/1 correct each
Day 5:  p1 611, p2 345995423801866 — 1/1 correct each
Day 6:  p1 4364617236318, p2 9077004354241 — 1/1 correct each
Day 7:  p1 1585, p2 16716444407407 — 1/1 correct each (p1 example caught a model error, no submit spent)
Day 8:  p1 97384, p2 9003685096 — 1/1 correct each
Day 9:  p1 4774877510, p2 1560475800 — 1/1 correct each (p1: only 2 opposite red corners needed, not 4; example caught it)
Day 10: p1 532, p2 18387 — 1/1 correct each (p2: ILP via PuLP/CBC; hand solver too slow on line 4)
Day 11: p1 615, p2 303012373210128 — 1/1 correct each
Day 12: p1 577, p2 (no numeric answer — free star, form shipped with answer=0) — 1/1 correct each (p1: CP-SAT per-region tiling, 1000/1000 decided, ~30 min wall across two runs after an exec-timeout kill; results.tsv resumable)

Total correct on first attempt: 24/24. Stars: 24. **2025 marathon COMPLETE.**

## Notes (Day 12)
- p2 was a story-only finale ("You go look for a ladder; only 23 stars to go."); the answer form arrived pre-filled with answer=0 and a [Finish Decorating the North Pole] button — submitting it awarded the final star (page: "You have completed Advent of Code!").
- Session cookie (temporary) expired mid-day; refresh from the managed browser's `session` cookie — write the BARE value to ~/.config/aoc/session (the CLI adds the `session=` prefix itself; storing `session=<value>` double-prefixes and silently breaks auth).
- `aoc parts` says "not visible yet" when auth silently fails — check `aoc status` logged_in=True before concluding Part Two is hidden.

## Submissions (2026, separate event)
- Day 1 p1: 76923790 correct; p2: 117046800 correct (Rust). Joined leaderboard 827731.
