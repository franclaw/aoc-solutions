#!/usr/bin/env python3
"""Sequential answer submitter with adaptive pacing. Usage: batch_submit.py JOB1 JOB2 ... where JOB = year:day:level"""
import html, re, subprocess, sys, time, urllib.request, pathlib

HOME=pathlib.Path.home()
COOKIE=(HOME/'.config/aoc/session').read_text().strip()

def answer_from_file(year, day, level):
    p=HOME/f'.openclaw/workspace/aoc2025/{year}/day{day:02d}/answer.txt'
    for l in p.read_text().splitlines():
        k,v=l.split(None,1)
        if k.strip()==level: return v.strip()
    raise SystemExit(f'no {level} in {p}')

def submit(year, day, level):
    ans=answer_from_file(year,day,level)
    print(f'FROM-FILE {level} = {ans}', flush=True)
    url=(f'https://adventofcode.com/{year}/day/{day}/answer'
         f'?level={level}&answer={urllib.parse.quote(ans)}')
    req=urllib.request.Request(url, headers={
        'Cookie':'session='+COOKIE,
        'User-Agent':'https://github.com/franclaw [mailto:franclaw@users.noreply.github.com]'})
    try:
        r=urllib.request.urlopen(req, timeout=30); t=html.unescape(r.read().decode())
    except urllib.error.HTTPError as e:
        t=html.unescape(e.read().decode()); code=e.code
    else: code=200
    for name,p in [('CORRECT',r"That's the right answer"),('WRONG',r'That is not the right answer'),
                   ('RATE_LIMITED',r'[Pp]lease wait|too recently'),('ALREADY_SOLVED',r'Did you already complete it'),
                   ('WRONG_LEVEL',r'right level'),('REDACTED',r"You haven't solved this"),
                   ('NOT_LOGGED_IN',r'You must login'),('DAY_LOCKED',r'before it unlocks')]:
        if re.search(p,t):
            w=re.search(r'wait (\d+)s',t)
            print(f'VERDICT {name}'+(f' wait={w.group(1)}s' if w else ''), flush=True)
            return name, int(w.group(1)) if w else None
    print(f'VERDICT UNKNOWN code={code} head={re.sub("<[^>]+>"," ",t)[:120]}', flush=True)
    return 'UNKNOWN', None

import urllib.parse
jobs=[j.split(':') for j in sys.argv[1:]]
for year,day,level in jobs:
    v,wait=submit(int(year),int(day),level)
    if v=='RATE_LIMITED':
        time.sleep((wait or 300)+90)      # server-stated wait + margin
    else:
        time.sleep(300)                   # calm spacing after judged POSTs
print('BATCH DONE', flush=True)
