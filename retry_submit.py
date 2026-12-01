#!/usr/bin/env python3
"""Adaptive rate-limit-aware submitter: reads the wait countdown off the page.
Usage: retry_submit.py YEAR DAY LEVEL ANSWER
"""
import sys, re, time, html, urllib.request, urllib.parse

YEAR, DAY, LEVEL, ANSWER = sys.argv[1:5]
COOKIE = open('/home/fduvivier/.config/aoc/session').read().strip()
URL = f'https://adventofcode.com/{YEAR}/day/{DAY}/answer'

def post():
    body = urllib.parse.urlencode({'level': LEVEL, 'answer': ANSWER}).encode()
    req = urllib.request.Request(URL, data=body)
    req.add_header('User-Agent', 'donbosco-aoc-bot (don-bosco openclaw)')
    req.add_header('Cookie', f'session={COOKIE}')
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    try:
        r = urllib.request.urlopen(req, timeout=30)
        return html.unescape(r.read().decode(errors='replace'))
    except urllib.error.HTTPError as e:
        return html.unescape(e.read().decode(errors='replace'))

for i in range(40):
    t = post()
    if "That's the right answer" in t: print(f'attempt {i+1}: CORRECT'); break
    if "That is not the right answer" in t: print(f'attempt {i+1}: WRONG'); break
    if "Did you already complete" in t or "already given that answer" in t:
        print(f'attempt {i+1}: ALREADY-GIVEN'); break
    m = re.search(r'(\d+) seconds? left', t)
    wait = min(int(m.group(1)) + 20, 900) if m else 180
    print(f'attempt {i+1}: rate-limited (wait={wait}s)', flush=True)
    time.sleep(wait)
else:
    print('GAVE UP after 40 attempts')
