#!/usr/bin/env python3
"""Submit answer, then VERIFY by page state (correct-marker count). Retries with backoff.
Usage: submit_verified.py YEAR:DAY:LEVEL ..."""
import html, re, sys, time, urllib.parse, urllib.request, pathlib

HOME=pathlib.Path.home()
COOKIE=(HOME/'.config/aoc/session').read_text().strip()
UA='https://github.com/franclaw [mailto:franclaw@users.noreply.github.com]'

def page(year, day, path=''):
    req=urllib.request.Request(f'https://adventofcode.com/{year}/day/{day}{path}',
                               headers={'Cookie':'session='+COOKIE,'User-Agent':UA})
    try:
        return urllib.request.urlopen(req, timeout=30).read().decode()
    except urllib.error.HTTPError as e:
        return e.read().decode(errors='replace')

def marks(year, day):
    return len(re.findall(r'puzzle answer was', page(year, day)))

def history_contains(year, day, answer):
    t=html.unescape(page(year, day, '/answer'))
    return re.sub(r'\s+','',answer) in re.sub(r'\s+','',t)

def answer_from_file(year, day, level):
    p=HOME/f'.openclaw/workspace/aoc2025/{year}/day{day:02d}/answer.txt'
    for l in p.read_text().splitlines():
        k,v=l.split(None,1)
        if k.strip()==level: return v.strip()
    raise SystemExit(f'no {level} in {p}')

def post(year, day, level, ans):
    body=urllib.parse.urlencode({'level':str(level),'answer':ans}).encode()
    req=urllib.request.Request(f'https://adventofcode.com/{year}/day/{day}/answer', data=body,
        headers={'Cookie':'***'+COOKIE,'Content-Type':'application/x-www-form-urlencoded','User-Agent':UA})
    try:
        r=urllib.request.urlopen(req, timeout=30); return r.read().decode()
    except urllib.error.HTTPError as e:
        return e.read().decode(errors='replace')

for job in sys.argv[1:]:
    year,day,level=job.split(':')
    year,day=int(year),int(day)
    lvl=1 if level=='p1' else 2
    ans=answer_from_file(year,day,'p'+str(lvl))
    before=marks(year,day)
    for attempt in range(3):
        print(f'== {year}/{day:02d} p{lvl} = {ans} (try {before})', flush=True)
        r=post(year,day,lvl,ans)
        time.sleep(5)
        after=marks(year,day)
        if after>before:
            print('VERIFIED-CORRECT', flush=True); break
        if history_contains(year,day,ans):
            print('VERIFIED-JUDGED-WRONG (answer now in history)', flush=True); break
        wait=[600,1200][attempt] if attempt<2 else 0
        print(f'  swallowed (page unchanged); backing off {wait}s', flush=True)
        if wait: time.sleep(wait)
    else:
        print('GAVE-UP-UNJUDGED', flush=True)
    time.sleep(180)
print('ALL DONE', flush=True)
