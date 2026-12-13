"""Dump a level-L room-grid + per-type D0 tables as a binary case file for rg.c.

Header: int32 N, int32 ntypes, int32 maxedge
then ntypes * (uint8 id, int32[16] D0 with -1 = unreachable)
then N*N uint8 room ids (row-major).
"""
import struct
import sys

import core
import exact

path, L = sys.argv[1], int(sys.argv[2])
out = sys.argv[3]
rooms, order = core.parse(open(path).read())
names = core.name_grid(rooms, order[0], L)
ids = sorted(rooms)
d0 = {c: exact.d0(g) for c, (g, _) in rooms.items()}
maxedge = max(v for c in ids for row in d0[c] for v in row if v < exact.INF)
with open(out, "wb") as f:
    f.write(struct.pack("<iii", names.shape[0], len(ids), maxedge))
    for c in ids:
        f.write(bytes([ord(c)]))
        f.write(struct.pack("<16i", *[(-1 if v >= exact.INF else v) for row in d0[c] for v in row]))
    f.write(names.tobytes())
print(f"wrote {out}: N={names.shape[0]} types={len(ids)} maxedge={maxedge}")
