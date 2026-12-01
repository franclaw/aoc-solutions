#!/usr/bin/env python3
"""Sequential answer SUBMITTER (form POST) with adaptive pacing.
Usage: batch_submit.py YEAR:DAY:LEVEL ..."""
import html, re, sys, time, urllib.parse, urllib.request, pathlib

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
    body=urllib.parse.urlencode({'level':str(level),'answer':ans}).encode()
    req=urllib.request.Request(f'https://adventofcode.com/{year}/day/{day}/answer', data=body, headers={
        'Cookie':'***'+COOKIE,
        'Content-Type':'application/x-www-form-urlencoded',
        'User-Agent':'https://github.com/franclaw [mailto:franclaw@users.noreply.github.com]'})
    try:
        r=urllib.request.urlopen(req, timeout=30); t=html.unescape(r.read().decode()); code=r.getcode()
    except urllib.error.HTTPError as e:
        t=html.unescape(e.read().decode(errors='replace')); code=e.code
    for name,p in [('CORRECT',r"That's the right answer"),('WRONG',r'That is not the right answer'),
                   ('RATE_LIMITED',r'[Pp]lease wait|too recently'),('ALREADY_SOLVED',r'Did you already complete it'),
                   ('WRONG_LEVEL',r'right level'),('REDACTED',r"You haven't solved this"),
                   ('NOT_LOGGED_IN',r'You must login'),('DAY_LOCKED',r'before it unlocks')]:
        if re.search(p,t):
            w=re.search(r'wait (\d+)s',t)
            print(f'VERDICT {name}'+(f' wait={w.group(1)}s' if w else ''), flush=True)
            return name, int(w.group(1)) if w else None
    print(f'VERDICT UNKNOWN code={code} head={re.sub("<[^>]+>"," ",t)[:150]}', flush=True)
    return 'UNKNOWN', None

if __name__=='__main__':
    jobs=[j.split(':') for j in sys.argv[1:]]
    for year,day,level in jobs:
        v,wait=submit(int(year),int(day),level)
        if v=='RATE_LIMITED':
            time.sleep((wait or 300)+120)
        else:
            time.sleep(360)
    print('BATCH DONE', flush=True)
