"""Turns a shape into a short SVG path of curves (Schneider's curve fitting, corners kept)."""
import numpy as np


def _bez(c, t):
    t = np.asarray(t)[:, None]
    return (1 - t) ** 3 * c[0] + 3 * (1 - t) ** 2 * t * c[1] + 3 * (1 - t) * t ** 2 * c[2] + t ** 3 * c[3]


def _gen(p, u, a, b):
    A = np.stack([a * (3 * (1 - u) ** 2 * u)[:, None], b * (3 * (1 - u) * u ** 2)[:, None]], 1)
    rest = p - _bez(np.array([p[0], p[0], p[-1], p[-1]]), u)
    C = np.einsum("nij,nkj->ik", A, A)
    X = np.einsum("nij,nj->i", A, rest)
    d = np.linalg.det(C)
    span = np.linalg.norm(p[-1] - p[0])
    l, r = (np.linalg.solve(C, X) if abs(d) > 1e-9 else (0, 0))
    if l < 1e-3 * span or r < 1e-3 * span or l > 3 * span or r > 3 * span:
        l = r = span / 3
    return np.array([p[0], p[0] + a * l, p[-1] + b * r, p[-1]])


def _again(c, p, u):
    d1, d2 = 3 * np.diff(c, axis=0), 6 * np.diff(c, 2, axis=0)
    t = u[:, None]
    q = _bez(c, u) - p
    v = (1 - t) ** 2 * d1[0] + 2 * (1 - t) * t * d1[1] + t ** 2 * d1[2]
    w = (1 - t) * d2[0] + t * d2[1]
    den = (v * v + q * w).sum(1)
    return np.clip(np.where(abs(den) > 1e-9, u - (q * v).sum(1) / np.where(den == 0, 1, den), u), 0, 1)


def _unit(v):
    n = np.linalg.norm(v)
    return v / n if n else v


def _fit(p, a, b, tol):
    if len(p) == 2:
        k = np.linalg.norm(p[1] - p[0]) / 3
        return [np.array([p[0], p[0] + a * k, p[1] + b * k, p[1]])]
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    u = s / s[-1]
    for _ in range(12):
        c = _gen(p, u, a, b)
        e = np.hypot(*(_bez(c, u) - p).T)
        if e.max() < tol:
            return [c]
        u = _again(c, p, u)
    k = min(max(int(e.argmax()), 1), len(p) - 2)
    m = max(1, min(4, k, len(p) - 1 - k))
    t = _unit(p[k - m] - p[k + m])
    return _fit(p[:k + 1], a, t, tol) + _fit(p[k:], -t, b, tol)


def path(shape, tol=.35, corner=32, move=lambda q: q, dec=1):
    out = []
    num = lambda v: f"{v:.{dec}f}".rstrip("0").rstrip(".") if dec else f"{v:.0f}"
    pt = lambda q: f"{num(q[0])} {num(q[1])}"
    for g in getattr(shape, "geoms", [shape]):
        if g.is_empty or g.geom_type != "Polygon":
            continue
        for r in [g.exterior, *g.interiors]:
            p = np.array(r.coords)[:-1]
            keep = np.hypot(*(p - np.roll(p, 1, 0)).T) > .05
            p = np.array([move(q) for q in p[keep]])
            # resample evenly, so that angles mean the same everywhere, but keep every sharp point
            n = len(p)
            back, ahead = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p
            ang = np.degrees(np.abs(np.arctan2(back[:, 0] * ahead[:, 1] - back[:, 1] * ahead[:, 0], (back * ahead).sum(1))))
            corners = [i for i in range(n) if ang[i] > corner]
            if not corners:
                corners = [0]
                closed = True
            else:
                closed = False
            d = [f"M{pt(p[corners[0]])}"]
            for i, c0 in enumerate(corners):
                c1 = corners[(i + 1) % len(corners)]
                idx = np.arange(c0, c1 + 1) if c1 > c0 else np.concatenate([np.arange(c0, n), np.arange(0, c1 + 1)])
                q = p[idx]
                end = q[-1] - q[0]
                off = np.abs(end[0] * (q[:, 1] - q[0, 1]) - end[1] * (q[:, 0] - q[0, 0])) / (np.hypot(*end) or 1)
                if len(q) == 2 or (not closed and np.hypot(*end) > 1 and off.max() < tol * .2):
                    d.append(f"L{pt(q[-1])}")
                    continue
                if closed:
                    t = _unit(p[1] - p[-1])
                    a, b = t, -t
                else:
                    a, b = _unit(q[1] - q[0]), _unit(q[-2] - q[-1])
                for c in _fit(q, a, b, tol):
                    d.append("C" + " ".join(pt(x) for x in c[1:]))
            out.append("".join(d) + "Z")
    return "".join(out)
