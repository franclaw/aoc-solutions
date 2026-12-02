#!/usr/bin/env python3
"""Sequential browser-path submissions via pw_submit.py, paced like a human UI user.
Usage: pw_queue.py SILENCE_SECONDS SPACING_SECONDS "YEAR DAY p1|p2" ..."""
import sys, subprocess, time

def main():
    silence, spacing = int(sys.argv[1]), int(sys.argv[2])
    targets = sys.argv[3:]
    if silence:
        print(f'sleeping {silence}s before first browser submit', flush=True)
        time.sleep(silence)
    for t in targets:
        y, d, lv = t.split()
        r = subprocess.run(['/home/fduvivier/.venvs/aoc/bin/python',
                            '/home/fduvivier/.openclaw/workspace/aoc2025/pw_submit.py', y, d, lv],
                           capture_output=True, text=True)
        v = (r.stdout or '').strip() or f'ERR {r.stderr[-200:]}'
        print(f'{t}: {v}', flush=True)
        if 'CORRECT' in v or 'ALREADY_SOLVED' in v:
            time.sleep(spacing)
            continue
        if 'RATE_LIMITED' in v:
            w = v.split('wait=')[-1] if 'wait=' in v else '900'
            try:
                wait = max(600, int(w) * 60 + 60)
            except ValueError:
                wait = 900
            print(f'rate-limited: sleeping {wait}s then retrying same target', flush=True)
            time.sleep(wait)
            r2 = subprocess.run(['/home/fduvivier/.venvs/aoc/bin/python',
                                 '/home/fduvivier/.openclaw/workspace/aoc2025/pw_submit.py', y, d, lv],
                                capture_output=True, text=True)
            v2 = (r2.stdout or '').strip() or f'ERR {r2.stderr[-200:]}'
            print(f'{t} RETRY: {v2}', flush=True)
            if 'CORRECT' in v2 or 'ALREADY_SOLVED' in v2:
                time.sleep(spacing)
                continue
            print('still not accepted, ABORT', flush=True)
            break
        # WRONG / LEVEL_MISMATCH / NO_FORM / UNKNOWN -> stop and let a human decide
        print('ABORT (needs judgment)', flush=True)
        break
    print('QUEUE END', flush=True)

if __name__ == '__main__':
    main()
