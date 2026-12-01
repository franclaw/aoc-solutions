#!/usr/bin/env python3
# Re-fetch a 2025 day page and extract Part Two text -> dayNN/puzzle_p2.md
import re, html, subprocess, os, sys

SESSION = open('/tmp/aoc2026/aoc_session.txt').read().strip()
BASE = os.path.expanduser('~/.openclaw/workspace/aoc2025')

def curl(url):
    r = subprocess.run(['curl','-s','--max-time','30','-H','User-Agent: donbosco-aoc-bot',
                        '-b',f'session={SESSION}',url], capture_output=True, text=True)
    return r.stdout

def to_md(fragment):
    frags = re.split(r'(<pre><code>.*?</code></pre>)', fragment, flags=re.S)
    out=[]
    for f in frags:
        if f.startswith('<pre>'):
            code = re.search(r'<pre><code>(.*?)</code></pre>', f, re.S).group(1)
            out.append('\n```\n'+html.unescape(code).rstrip('\n')+'\n```\n')
        else:
            f = re.sub(r'<span title="([^"]*)">([^<]*)</span>', r'\2 (\1)', f)
            f = re.sub(r'<[^>]+>', '', f)
            f = html.unescape(f)
            f = re.sub(r'[ \t]+', ' ', f)
            f = re.sub(r'\n{2,}', '\n\n', f)
            out.append(f)
    return ''.join(out).strip()

for day in [int(x) for x in sys.argv[1:]]:
    d = f'{BASE}/day{day:02d}'
    t = curl(f'https://adventofcode.com/2025/day/{day}')
    arts = re.findall(r'<article[^>]*>(.*?)</article>', t, re.S)
    if len(arts) < 2:
        print(f'{day}: NO_PART2 (articles={len(arts)})'); continue
    md = to_md(arts[1])
    open(f'{d}/puzzle_p2.md','w').write(md)
    print(f'{day}: p2 saved {len(md)}b')
