import solve

prog = solve.parse("example_1.txt")
expected = """412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441,
442, 447,
448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507"""
expected = set(int(x) for x in expected.replace(",", " ").split())

pre = set(solve.solve_count(prog, 2026)[1])
brute = {a for a in range(-20000, 20001) if solve.run(prog, a) == 2026}

print("backward == puzzle's listed set:", pre == expected, "count:", len(pre))
print("backward == brute force:", pre == brute, "brute count:", len(brute))
