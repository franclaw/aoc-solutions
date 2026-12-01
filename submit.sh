#!/usr/bin/env bash
# submit.sh DAY LEVEL ANSWER  -> posts to AoC 2025 as franclaw, prints VERDICT line.
# Sleeps 13s before every POST to respect the account-wide rate limit.
set -u
SESSION=$(cat /tmp/aoc2026/aoc_session.txt)
DAY=$1; LEVEL=$2; ANSWER=$3
sleep 13
RESP=$(curl -s --max-time 30 -H "User-Agent: donbosco-aoc-bot" -b "session=$SESSION" \
  --data-urlencode "level=$LEVEL" --data-urlencode "answer=$ANSWER" \
  "https://adventofcode.com/2025/day/$DAY/answer")
echo "$RESP" | python3 -c '
import sys,re,html
t=sys.stdin.read()
pats=[("CORRECT",r"That.s the right answer"),("WRONG",r"That is not the right answer"),
("TOO_HIGH",r"Too high"),("TOO_LOW",r"Too low"),("RATELIMIT",r"[Pp]lease wait"),
("REDACTED",r"You haven.t solved this"),("SOLVED_ALREADY",r"[Dd]on.t bring the answer too soon|already completed|right level"),
("NOT_LOGGED_IN",r"You must login")]
for name,p in pats:
    m=re.search(p,t)
    if m:
        print(name)
        if name=="WRONG":
            hint=re.findall(r"was not produced by your code|are 3[^.]*|your answer[^.]*|It is not the right answer for level \d",t)
        sys.exit(0)
print("UNKNOWN "+html.unescape(re.sub("<[^>]+>"," ",re.sub(r"\s+"," ",t)))[:200])'
