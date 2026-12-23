"""Builds the tower of this repository, one stage at a time. Usage: python3 build.py 6
Units: meters, Z up. A simplified version of the stone and glass tower modeled in ABRH."""
import sys
from math import cos, sin, pi, radians

T = []  # triangles

def prism(poly, z0, z1, top=None):
    """Vertical solid from a counter-clockwise outline (top = outline at z1, if different)."""
    b, t = [(x, y, z0) for x, y in poly], [(x, y, z1) for x, y in (top or poly)]
    n = len(poly)
    for i in range(1, n - 1):
        T.append((b[0], b[i + 1], b[i])); T.append((t[0], t[i], t[i + 1]))
    for i in range(n):
        j = (i + 1) % n
        T.append((b[i], b[j], t[j])); T.append((b[i], t[j], t[i]))

def rect(w, d, a=0.0, cx=0.0, cy=0.0):
    c, s = cos(a), sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2))]

def disc(r, n, cx, cy):
    return [(cx + r * cos(2 * pi * i / n), cy + r * sin(2 * pi * i / n)) for i in range(n)]

W, D, BASE, FLOOR, N = 24.0, 18.0, 14.0, 3.4, 12
twist = lambda i: radians(2.5 * i)

def foundations():
    for x in (-10, -5, 0, 5, 10):
        for y in (-7, 0, 7):
            prism(rect(.8, .8, 0, x, y), -12, -1.6)
    prism(rect(W + 3, D + 3), -1.6, 0)

def stone_base():
    prism(rect(W - 4, D - 4), 0, BASE - 2.4)
    prism(rect(W + 1.6, D + 1.6), 0, .9)
    for i in range(7):
        x = -W/2 + .9 + i * (W - 1.8) / 6
        for y in (-D/2 + .9, D/2 - .9):
            prism(disc(.8, 10, x, y), .9, BASE - 2.4, disc(.66, 10, x, y))
    for i in range(1, 5):
        y = -D/2 + .9 + i * (D - 1.8) / 5
        for x in (-W/2 + .9, W/2 - .9):
            prism(disc(.8, 10, x, y), .9, BASE - 2.4, disc(.66, 10, x, y))
    prism(rect(W, D), BASE - 2.4, BASE - .7)
    prism(rect(W + 1.8, D + 1.8), BASE - .7, BASE)

def frame():
    prism(rect(6, 5), BASE, BASE + N * FLOOR + 3)
    for i in range(N):
        a, z = twist(i), BASE + i * FLOOR
        for x, y in ((-9, -6), (0, -6), (9, -6), (-9, 6), (0, 6), (9, 6)):
            prism(rect(.5, .5, a, x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)), z, z + FLOOR)

def slabs():
    for i in range(N + 1):
        prism(rect(W - 1, D - 1, twist(i)), BASE + i * FLOOR - .35, BASE + i * FLOOR)

def glass():
    for i in range(N):
        prism(rect(W - 3.4, D - 3.4, twist(i)), BASE + i * FLOOR, BASE + (i + 1) * FLOOR - .35)

def roof():
    a, z = twist(N), BASE + N * FLOOR
    for w, d, x, y in ((W-1, .3, 0, -D/2+.65), (W-1, .3, 0, D/2-.65), (.3, D-1.6, -W/2+.65, 0), (.3, D-1.6, W/2-.65, 0)):
        prism(rect(w, d, a, x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)), z, z + 1.1)
    for x, y in ((-8, -5), (8, 5), (8, -5)):
        X, Y = x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)
        prism(disc(.15, 6, X, Y), z, z + 1.6)
        prism(disc(.5, 8, X, Y), z + 1.6, z + 2.6, disc(1.3, 8, X, Y)); prism(disc(1.3, 8, X, Y), z + 2.6, z + 3.8, disc(.3, 8, X, Y))

STAGES = [foundations, stone_base, frame, slabs, glass, roof]

if __name__ == "__main__":
    for stage in STAGES[: int(sys.argv[1]) if len(sys.argv) > 1 else len(STAGES)]:
        stage()
    out = ["solid ABRH"]
    for p, q, r in T:
        u, v = [q[i] - p[i] for i in range(3)], [r[i] - p[i] for i in range(3)]
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); l = sum(c*c for c in n) ** .5 or 1
        out.append("facet normal %.2f %.2f %.2f\nouter loop" % tuple(c / l for c in n))
        out += ["vertex %.3f %.3f %.3f" % c for c in (p, q, r)] + ["endloop\nendfacet"]
    open("tower.stl", "w").write("\n".join(out + ["endsolid ABRH"]) + "\n")
    print(len(T), "triangles")
