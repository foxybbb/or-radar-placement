"""Independent checks of the radar-placement prototype (proto_placement.py).
1. exact body occlusion (Liang-Barsky) vs the sampled occlusion used in build_instance
2. exact Pareto front: epsilon-constraint over DISTINCT baseline levels with a lexicographic step,
   every MILP status recorded (0 = proven optimal)
3. LP relaxation bound of formulation F2
4. dense coverage / baseline check of a layout at many ranges (blind zones off the design ring)
"""
import numpy as np, bisect, time
import proto_placement as pp


def occluded_exact(p, t, L, W, tol=1e-9):
    """True if the open segment p->t passes through the interior of the rectangle."""
    d = t - p
    t0, t1 = 0.0, 1.0
    for k, (lo, hi) in enumerate(((-L / 2, L / 2), (-W / 2, W / 2))):
        if abs(d[k]) < 1e-15:
            if p[k] < lo - tol or p[k] > hi + tol:
                return False
        else:
            a, b = (lo - p[k]) / d[k], (hi - p[k]) / d[k]
            if a > b:
                a, b = b, a
            t0, t1 = max(t0, a), min(t1, b)
            if t0 > t1:
                return False
    if t1 - t0 <= 1e-9:
        return False
    m = p + 0.5 * (t0 + t1) * d
    return abs(m[0]) < L / 2 - 1e-7 and abs(m[1]) < W / 2 - 1e-7


def sees(r, psi, t, L, W, fov_half=45.0, rmin=0.2, rmax=15.0):
    v = t - r
    dist = np.hypot(*v)
    if dist < rmin or dist > rmax:
        return False
    ang = np.degrees(np.angle(np.exp(1j * (np.arctan2(v[1], v[0]) - psi))))
    return abs(ang) <= fov_half + 1e-9 and not occluded_exact(r, t, L, W)


def visibility_exact(I, L, W, fov_half=45.0, r_eval=1.5):
    th = I['th']
    T = r_eval * np.c_[np.cos(th), np.sin(th)]
    a = np.zeros_like(I['a'])
    for i, (_, r, psi) in enumerate(I['poses']):
        for d in range(len(th)):
            a[i, d] = sees(r, psi, T[d], L, W, fov_half)
    return a


def eta_of(I, x):
    """Guaranteed baseline of a layout: min over critical d of the best installed pair seeing d."""
    on = set(np.where(np.asarray(x) > 0.5)[0])
    best = {d: 0.0 for d in np.where(I['crit'])[0]}
    for (p, q) in I['pairs']:
        if p in on and q in on:
            for d, b in I['B'][(p, q)].items():
                if d in best and b > best[d]:
                    best[d] = b
    return min(best.values())


def exact_front(I, time_limit=300):
    """Lexicographic epsilon-constraint over distinct baseline levels. Returns points and solve log."""
    crit = I['crit']
    levels = sorted({round(b, 9) for pq in I['pairs'] for d, b in I['B'][pq].items() if crit[d]})
    log, front = [], []
    r = pp.solve_F2(I, 0.0, time_limit=time_limit)
    log.append((0.0, r['cost'], r['status'], r['time']))
    if r['cost'] is None:
        return front, log, levels
    cost, eta = round(r['cost']), eta_of(I, r['x'])
    x = r['x']
    while True:
        k = bisect.bisect_right(levels, round(eta, 9) + 1e-9)
        if k >= len(levels):
            front.append((cost, eta, x)); break
        nxt = levels[k]
        r = pp.solve_F2(I, nxt, time_limit=time_limit)
        log.append((nxt, r['cost'], r['status'], r['time']))
        if r['cost'] is None:
            front.append((cost, eta, x)); break
        c2, e2 = round(r['cost']), eta_of(I, r['x'])
        assert e2 >= nxt - 1e-9
        if c2 > cost:
            front.append((cost, eta, x))
        cost, eta, x = c2, e2, r['x']
    return front, log, levels


def dense_check(I, x, L, W, fov_half=45.0, crit_half=45.0, ranges=(0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 14.0), step_deg=1.0):
    """Coverage and guaranteed baseline of layout x on rings other than the design ring."""
    on = [i for i in range(len(I['poses'])) if x[i] > 0.5]
    ang = np.radians(np.arange(-180, 180, step_deg))
    rows = []
    for R in ranges:
        blind, nocrit, eta_r, n_pts, n_crit = 0, 0, np.inf, 0, 0
        for a in ang:
            t = R * np.array([np.cos(a), np.sin(a)])
            if abs(t[0]) <= L / 2 and abs(t[1]) <= W / 2:
                continue  # inside the body
            n_pts += 1
            S = [i for i in on if sees(I['poses'][i][1], I['poses'][i][2], t, L, W, fov_half)]
            if not S:
                blind += 1
            if abs(np.degrees(a)) <= crit_half + 1e-9:
                n_crit += 1
                best = 0.0
                for u in range(len(S)):
                    for v in range(u + 1, len(S)):
                        rp, rq = I['poses'][S[u]][1], I['poses'][S[v]][1]
                        los = t - (rp + rq) / 2; los /= np.linalg.norm(los)
                        b = rq - rp
                        best = max(best, abs(b[0] * los[1] - b[1] * los[0]))
                if best == 0.0:
                    nocrit += 1
                eta_r = min(eta_r, best)
        rows.append(dict(range_m=R, points=n_pts, blind_pct=100 * blind / n_pts, crit_points=n_crit,
                         crit_without_pair_pct=100 * nocrit / max(n_crit, 1), eta_m=eta_r))
    return rows
