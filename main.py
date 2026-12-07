import json, os, urllib.request as U

E = os.environ["MAKEFUN_ENV_URL"]
D = {"b": 1, "B": 2, "w": -1, "W": -2, ".": 0}
K = ((1, 1), (1, -1), (-1, 1), (-1, -1))
DK = [i for i in range(64) if (i // 8 + i % 8) % 2 < 1]
BUD = 12000
T = {}


def P(p, b):
    r = U.Request(E + p, json.dumps(b).encode(), {"content-type": "application/json"})
    return json.load(U.urlopen(r))


def bd(s):
    b = [0] * 64
    for i, c in enumerate(s):
        r = i // 4
        b[r * 8 + (i % 4) * 2 + r % 2] = D[c]
    return b


def js(b, i, d, p, o):
    f, r, q = i % 8, i // 8, b[i]
    n = len(o)
    for x, y in (K if abs(q) == 2 else ((1, d), (-1, d))):
        if 0 <= f + 2 * x < 8 and 0 <= r + 2 * y < 8:
            m = (r + y) * 8 + f + x
            l = (r + 2 * y) * 8 + f + 2 * x
            if b[m] * d < 0 and not b[l]:
                b[i] = 0
                b[l] = q
                t = b[m]
                b[m] = 0
                if q == d and r + 2 * y in (0, 7):
                    o.append(p + [l])
                else:
                    js(b, l, d, p + [l], o)
                b[m] = t
                b[l] = 0
                b[i] = q
    if len(o) == n and len(p) > 1:
        o.append(p)


def gn(b, d):
    o = []
    for i in DK:
        if b[i] and b[i] * d > 0:
            js(b, i, d, [i], o)
    if o:
        return o
    for i in DK:
        q = b[i]
        if not q or q * d < 0:
            continue
        f, r = i % 8, i // 8
        for x, y in (K if abs(q) == 2 else ((1, d), (-1, d))):
            if 0 <= f + x < 8 and 0 <= r + y < 8:
                j = (r + y) * 8 + f + x
                if not b[j]:
                    o.append([i, j])
    return o


def ev(b):
    s = 0
    for i in DK:
        q = b[i]
        if q:
            g = 1 if q > 0 else -1
            r = i // 8 if g > 0 else 7 - i // 8
            s += g * (160 if abs(q) == 2 else 100 + 4 * r + (2 <= i % 8 <= 5) * 6 - (r < 1) * 3)
    return s


N = 0


def ap(b, m, d):
    b = b[:]
    q = b[m[0]]
    b[m[0]] = 0
    for i, j in zip(m, m[1:]):
        if abs(i % 8 - j % 8) == 2:
            b[((i // 8 + j // 8) // 2) * 8 + (i % 8 + j % 8) // 2] = 0
        b[i] = 0
        b[j] = q
    if q == d and m[-1] // 8 in (0, 7):
        b[m[-1]] = q * 2
    return b


def S(b, d, dp, a, c):
    global N
    N -= 1
    if N < 0 or dp < 1:
        return ev(b) * d
    k = (tuple(b), d)
    t = T.get(k)
    if t and t[0] >= dp:
        return t[1]
    o = gn(b, d)
    if not o:
        return -1500 + dp
    if len(o) > 1:
        o.sort(key=lambda m: -len(m))
    v = -9999
    for m in o:
        w = -S(ap(b, m, d), -d, dp - 1, -c, -a)
        if w > v:
            v = w
        if v > a:
            a = v
        if a >= c:
            break
    T[k] = (dp, v)
    return v


def pick(b, d):
    global N
    T.clear()
    o = gn(b, d)
    if len(o) < 2:
        return o[0]
    o.sort(key=lambda m: -len(m))
    bm = o[0]
    for dp in range(1, 16):
        N = BUD
        a, cand = -9999, None
        for m in o:
            w = -S(ap(b, m, d), -d, dp - 1, -9999, -a)
            if N < 0:
                break
            if w > a:
                a, cand = w, m
        if cand:
            bm = cand
            o = [cand] + [x for x in o if x != cand]
        if N < 0:
            break
    return bm


def mv(m):
    return "".join("abcdefgh"[i % 8] + str(i // 8 + 1) for i in m)


while True:
    g = P("/game", {})
    if g["status"] == "done":
        break
    while g["status"] == "your_move":
        s = g["position"].split()
        w = pick(bd(s[0]), 1 if s[1] == "b" else -1)
        t = mv(w)
        if g["legal_moves"] and t not in g["legal_moves"]:
            t = g["legal_moves"][0]
        g = P("/move", {"game": g["game"], "move": t})
