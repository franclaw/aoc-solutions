"""Center-lattice (slot) pipeline on the EXAMPLE: does the restricted pipeline
reproduce the full exact model at k=1..4 (40,222,1168,6006) and the stated
k=8 oracle 19472200? H-invariant failures are expected here (the example is
fully connected) — we want the ANSWER values, not H."""
import sys, time
import model, slot

rooms, order = model.parse(open("example_1.txt").read())
root = order[0]
m = len(rooms[root][0])
T = slot.level1_tables(rooms)
print(f"d=1 (k=1) pipeline answer: {slot.answer(T, root, m)}  (expected 40)", flush=True)
for d in range(2, 9):
    t0 = time.time()
    T = {r: slot.compose_slot(t, T) for r, (_, t) in rooms.items()}
    print(f"d={d} (k={d}) pipeline answer: {slot.answer(T, root, m)}  ({time.time()-t0:.1f}s)", flush=True)
