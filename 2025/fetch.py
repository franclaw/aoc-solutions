#!/usr/bin/env python3
import re, html, subprocess, os, time, sys

SESSION = open('/tmp/aoc2026/aoc_session.txt').read().strip()
BASE = os.path.expanduser('~/.openclaw/workspace/aoc2025')
os.makedirs(BASE, exist_ok=True)

def curl(url):
    r = subprocess.run(['curl','-s','--max-time','30','-H','User-Agent: donbosco-aoc-bot',
                        '-b',f'session={SESSION}',url], capture_output=True, text=True)
    return r.stdout

def to_md(fragment):
    # protect pre/code blocks
    frags = re.split(r'(<pre><code>.*?</code></pre>)', fragment, flags=re.S)
    out=[]
    for f in frags:
        if f.startswith('<pre>'):
            code = re.search(r'<pre><code>(.*?)</code></pre>', f, re.S).group(1)
            out.append('\n```\n'+html.unescape(code).rstrip('\n')+'\n```\n')
        else:
            f = re.sub(r'<span title="([^"]*)">([^<]*)</span>', r'\2 (\1)', f)
            f = re.sub(r'<h2[^>]*>(.*?)</h2>', lambda m: '\n## '+re.sub('<[^>]+>','',m.group(1)).strip()+'\n', f)
            f = re.sub(r'<[^>]+>', '', f)
            f = html.unescape(f)
            f = re.sub(r'[ \t]+', ' ', f)
            f = re.sub(r'\n{2,}', '\n\n', f)
            out.append(f)
    return ''.join(out).strip()

for day in range(1,26):
    d = f'{BASE}/day{day:02d}'
    os.makedirs(d, exist_ok=True)
    puzzle_path = f'{d}/puzzle.md'; input_path = f'{d}/input.txt'
    if os.path.exists(puzzle_path) and os.path.getsize(puzzle_path)>500 and os.path.exists(input_path) and os.path.getsize(input_path)>50:
        continue
    t = curl(f'https://adventofcode.com/2025/day/{day}')
    if 'Puzzle not prepared' in t or '<main>' not in t:
        print(f'DAY {day}: page fetch problem'); continue
    arts = re.findall(r'<article[^>]*>(.*?)</article>', t, re.S)
    md = '\n\n'.join(to_md(a) for a in arts)
    open(puzzle_path,'w').write(md)
    time.sleep(0.7)
    inp = curl(f'https://adventofcode.com/2025/day/{day}/input')
    if 'Puzzle inputs differ' in inp:
        print(f'DAY {day}: NOT LOGGED IN'); sys.exit(1)
    open(input_path,'w').write(inp)
    time.sleep(0.7)
    print(f'day {day}: puzzle {len(md)}b, input {len(inp)}b')
print('FETCH DONE')
