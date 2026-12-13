"""Seeded 2D chase model on a 12 m x 12 m Quad. Mirrored line-for-line in simulator.html.
It is a stylised model, NOT a reconstruction of real chases."""
import math

def hyp(x, y): return math.sqrt(x * x + y * y)
# 16 headings, rounded so Python and JavaScript use identical values
DIRS = [(round(math.cos(k * math.pi / 8), 12), round(math.sin(k * math.pi / 8), 12)) for k in range(16)]

SIZE, DT, LIMIT = 12.0, 0.05, 20.0
# (x, y, radius): a generic layout, not the official Quad
OBSTACLES = [(3.0, 3.0, 0.9), (9.0, 3.2, 0.8), (6.0, 6.0, 1.3), (3.2, 9.0, 0.8), (9.0, 9.0, 0.9)]
DEFAULTS = dict(chaser_speed=3.4, evader_speed=3.8, chaser_agility=7.0, evader_agility=20.0,
                reach=0.65, chaser_read=0.15, noise=0.3)
EVADER_DRAG, CHASER_DRAG = 0.85, 0.50   # speed kept while moving through an obstacle

def rng(seed):
    """mulberry32, so Python and JavaScript draw the same numbers."""
    a = [seed & 0xFFFFFFFF]
    def imul(x, y): return (x * y) & 0xFFFFFFFF
    def f():
        a[0] = (a[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = a[0]
        t = imul(t ^ (t >> 15), t | 1)
        t ^= (t + imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF
        return (t ^ (t >> 14)) / 4294967296
    return f

def clamp(v, lo=0.3, hi=SIZE - 0.3): return max(lo, min(hi, v))

def blocked(ax, ay, bx, by):
    """True if an obstacle sits between the two athletes."""
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy or 1e-9
    for ox, oy, r in OBSTACLES:
        t = max(0.0, min(1.0, ((ox - ax) * dx + (oy - ay) * dy) / L))
        if hyp(ax + t * dx - ox, ay + t * dy - oy) < r * 0.6:
            return True
    return False

def move(p, v, tx, ty, speed, agility, drag):
    d = hyp(tx, ty) or 1e-9
    wx, wy = tx / d * speed, ty / d * speed
    ex, ey = wx - v[0], wy - v[1]
    e = hyp(ex, ey)
    k = min(1.0, agility * DT / e) if e > 0 else 0.0
    v[0] += ex * k; v[1] += ey * k
    inside = any(hyp(p[0] - ox, p[1] - oy) < r for ox, oy, r in OBSTACLES)
    s = drag if inside else 1.0        # vaulting through an obstacle costs speed
    p[0] = clamp(p[0] + v[0] * DT * s); p[1] = clamp(p[1] + v[1] * DT * s)

def chase(seed, record=False, **kw):
    P = {**DEFAULTS, **kw}
    R = rng(seed)
    # per-chase form: each athlete has a better or worse run
    cs = P['chaser_speed'] * (0.9 + 0.2 * R()); es = P['evader_speed'] * (0.9 + 0.2 * R())
    c, e = [1.0, 1.0], [11.0, 11.0]; cv, ev = [0.0, 0.0], [0.0, 0.0]
    aim = (0.0, 0.0); frames = []; closest = 99.0; near = 0; was_near = False
    for i in range(int(LIMIT / DT)):
        t = i * DT
        if i % 3 == 0:                  # evader re-decides every 0.15 s
            best = -1e9
            for dx, dy in DIRS:
                x = clamp(e[0] + dx * 1.6); y = clamp(e[1] + dy * 1.6)
                mx, my = (e[0] + x) / 2, (e[1] + y) / 2
                path = min(hyp(x - c[0], y - c[1]), hyp(mx - c[0], my - c[1]), 6.0)
                score = path + (2.2 if blocked(c[0], c[1], x, y) else 0.0)
                score += 0.45 * min(x, SIZE - x, 3) + 0.45 * min(y, SIZE - y, 3)   # avoid corners
                score += R() * P['noise'] * 2
                if score > best: best, aim = score, (x, y)
        fatigue = 1 - 0.10 * t / LIMIT
        move(e, ev, aim[0] - e[0], aim[1] - e[1], es * fatigue, P['evader_agility'], EVADER_DRAG)
        lead = P['chaser_read'] * (0.5 + R())
        move(c, cv, e[0] + ev[0] * lead - c[0], e[1] + ev[1] * lead - c[1], cs * fatigue, P['chaser_agility'], CHASER_DRAG)
        gap = hyp(c[0] - e[0], c[1] - e[1])
        hidden = blocked(c[0], c[1], e[0], e[1])
        if record: frames.append([round(c[0], 2), round(c[1], 2), round(e[0], 2), round(e[1], 2)])
        if t > 0.5:
            closest = min(closest, gap)
            is_near = gap < P['reach'] + 0.35
            if is_near and not was_near: near += 1
            was_near = is_near
            if gap < P['reach'] and not (hidden and gap > P['reach'] * 0.6):
                return dict(seed=seed, evaded=False, time=round(t, 2), closest=closest, near=near, frames=frames)
    return dict(seed=seed, evaded=True, time=LIMIT, closest=closest, near=near, frames=frames)

def highlight(r, P):
    """Rank escapes: more near misses first, then how thin the closest one was."""
    return r['near'] * 10 + max(0.0, P['reach'] + 1 - r['closest']) * 5
