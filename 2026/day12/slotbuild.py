"""Run the slot/center-lattice composition to depth k with per-level timing,
H-invariant checks, and the per-depth map-crossing answer (cross-checked
against brute-verified facts: d=1 INF, d=2 INF for the real input)."""
import sys, time, json
import model, slot

path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
K = int(sys.argv[2]) if len(sys.argv) > 2 else 8
rooms, order = model.parse(open(path).read())
root = order[0]
m = len(rooms[root][0])
print(f"rooms={len(rooms)} root={root} m={m} depth={K}", flush=True)
T = {}
out = {}
t1 = time.time()
T = slot.level1_tables(rooms)
bad = slot.check_invariant(T, m, name="L1")
print(f"depth 1: compose {time.time()-t1:.1f}s H-violations: {bad}", flush=True)
out[1] = slot.answer(T, root, m)
print(f"d=1 answer (real k=1; brute-verified INF=1125899906842624): {out[1]}", flush=True)
if bad:
    sys.exit("H(1) FAILED — aborting")

for d in range(2, K + 1):
    t0 = time.time()
    T = {r: slot.compose_slot(t, T) for r, (_, t) in rooms.items()}
    bad = slot.check_invariant(T, m, name=f"L{d}")
    ans = slot.answer(T, root, m)
    print(f"depth {d}: compose {time.time()-t0:.1f}s H-violations: {bad} answer={ans}", flush=True)
    out[d] = ans
    if bad:
        sys.exit(f"H({d}) FAILED — aborting")
json.dump(out, open(f"slot_answers_{path}.json", "w"), indent=1)
print("DONE", json.dumps(out), flush=True)
