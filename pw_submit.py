#!/usr/bin/env python3
"""Submit an AoC answer through a real browser (Playwright), like the UI does.
Usage: pw_submit.py YEAR DAY p1|p2"""
import sys, pathlib, re
from playwright.sync_api import sync_playwright

HOME = pathlib.Path.home()
COOKIE = (HOME / '.config/aoc/session').read_text().strip()

def answer_from_file(year, day, lv):
    p = HOME / f'.openclaw/workspace/aoc2025/{year}/day{day:02d}/answer.txt'
    for l in p.read_text().splitlines():
        k, v = l.split(None, 1)
        if k.strip() == lv:
            return v.strip()
    raise SystemExit(f'no {lv} in {p}')

def verdict_text(page):
    t = page.inner_text('body')
    # keep verbatim server sentences for the record
    raw = pathlib.Path('/home/fduvivier/.openclaw/workspace/aoc2025/last_verdict.txt')
    for pat in [r"[^\n]*(?:correct answer|right answer|not the right answer|already complete|too recently|Please wait|You must)[^\n]*", r"[^\n]*(?:correct answer|right answer|not the right answer|already complete|too recently|please wait|You must)[^\n]*"]:
        hits = re.findall(pat, t)
        if hits:
            raw.write_text('\n'.join(hits) + '\n')
            break
    for name, pat in [('CORRECT', r"[Tt]hat's the right answer"),
                      ('WRONG', r"[Tt]hat(?:\u2019'?s|\s+is)? not the right answer"),
                      ('ALREADY_SOLVED', r'[Dd]id you already complete it'),
                      ('RATE_LIMITED', r'[Pp]lease wait|too recently'),
                      ('REDACTED', r"[Yy]ou haven't solved this"),
                      ('NOT_LOGGED_IN', r'[Yy]ou must')]:
        if re.search(pat, t):
            if name == 'RATE_LIMITED':
                w = re.search(r'[Pp]lease wait (\d+)', t)
                return f'RATE_LIMITED wait={w.group(1) if w else "?"}'
            return name
    return 'UNKNOWN'

def main():
    year, day, lv = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    lvl = '1' if lv == 'p1' else '2'
    ans = answer_from_file(year, day, lv)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path='/usr/bin/chromium')
        ctx = browser.new_context()
        ctx.add_cookies([{'name': 'session', 'value': COOKIE,
                          'domain': '.adventofcode.com', 'path': '/'}])
        page = ctx.new_page()
        page.goto(f'https://adventofcode.com/{year}/day/{day}', wait_until='domcontentloaded')
        form = page.locator('form[action$="/answer"]')
        if form.count() == 0:
            print('NO_FORM (level not unlocked or layout changed)')
            browser.close()
            return
        rendered_level = form.locator('input[name="level"]').first.input_value()
        if rendered_level != lvl:
            print(f'LEVEL_MISMATCH page targets level {rendered_level}, wanted {lvl}')
            browser.close()
            return
        page.fill('form[action$="/answer"] input[name="answer"]', ans)
        page.click('form[action$="/answer"] input[type=submit]')
        page.wait_for_load_state('networkidle', timeout=30000)
        print(verdict_text(page))
        browser.close()

if __name__ == '__main__':
    main()
