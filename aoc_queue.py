#!/usr/bin/env python3
"""Single submission queue runner: sleeps the exact countdown AoC reports.
Max 2 JUDGED attempts per part; rate-limit responses don't count as judged but
are capped per item so the runner can never loop forever on one part.
"""
import sys, re, time, html, urllib.request, urllib.parse

CK = open('/home/fduvivier/.config/aoc/session').read().strip()

def post(y, d, l, a):
    req = urllib.request.Request(f'https://adventofcode.com/{y}/day/{d}/answer',
                                 data=urllib.parse.urlencode({'level': str(l), 'answer': str(a)}).encode())
    req.add_header('User-Agent', 'donbosco-aoc-bot (don-bosco openclaw)')
    req.add_header('Cookie', f'session={CK}')
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    try:
        r = urllib.request.urlopen(req, timeout=30)
        body = r.read().decode(errors='replace')
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors='replace')
    return html.unescape(body)

def banner(body):
    m = re.search(r'<div[^>]*class="info"[^>]*>(.*?)</div>', body, re.S)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', m.group(1)))[:300] if m else ''

QUEUE = [
    (2024, 6, 2, '1704'),
    (2024, 7, 1, '4122618559853'),
    (2024, 7, 2, '227615740238334'),
    (2024, 8, 1, '289'),
    (2024, 8, 2, '1030'),
]

for y, d, l, a in QUEUE:
    judged = waits = 0
    while judged < 2 and waits < 5:
        body = post(y, d, l, a)
        info = banner(body)
        if "That's the right answer" in body:
            print(f'{y}/{d}/p{l} {a}: CORRECT', flush=True); break
        if "That is not the right answer" in body:
            judged += 1
            print(f'{y}/{d}/p{l} try {judged}: WRONG ({a}) info={info}', flush=True)
            break  # same answer is pointless; main session re-solves
        if "too recently" in body or "already given that answer" in body:
            m = re.search(r'(\d+)\s*(?:s\b|seconds?)', body)
            w = min(int(m.group(1)) + 30, 900) if m else 180
            waits += 1
            print(f'{y}/{d}/p{l}: rate-limited, sleeping {w}s (wait {waits}/5)', flush=True)
            time.sleep(w)
            continue
        if "solved this level" in body or "before it unlocks" in body:
            print(f'{y}/{d}/p{l}: locked, skipping', flush=True); break
        print(f'{y}/{d}/p{l}: UNEXPECTED info={info} head={re.sub(chr(60)+"[^>]+"+chr(62)," ",body)[:200]}', flush=True)
        break
    else:
        print(f'{y}/{d}/p{l}: SET ASIDE after judged={judged} waits={waits}', flush=True)
    time.sleep(15)  # generous gap between parts
print('QUEUE DONE', flush=True)
