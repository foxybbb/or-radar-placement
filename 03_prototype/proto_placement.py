"""Prototype: radar-module placement on a robot body (synthetic rectangle).
F1 = formulation from the course plan (pair-per-direction variables s_pqd, max eta under cost budget).
F2 = strengthened threshold formulation (pair variables y_pq, min cost for a given eta level;
     cost-bottleneck structure as in Gadegaard et al. 2018).
Solver: HiGHS through scipy.optimize.milp. Geometry is SYNTHETIC (0.8 m x 0.6 m rectangle)."""
import numpy as np, itertools, time
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix

def build_instance(L=0.8, W=0.6, step=0.10, yaws_deg=(-30, 0, 30), fov_half=45.0,
                   r_eval=1.5, n_dir=72, crit_half=45.0, k_crit=2, rmax=15.0):
    # mount points on the perimeter (x forward), outward normal
    pts = []
    for x in np.arange(-L/2, L/2 + 1e-9, step):
        pts += [((x,  W/2), np.pi/2), ((x, -W/2), -np.pi/2)]
    for y in np.arange(-W/2 + step, W/2 - 1e-9, step):
        pts += [(( L/2, y), 0.0), ((-L/2, y), np.pi)]
    poses = [(i, np.array(p), n + np.radians(dy)) for i, (p, n) in enumerate(pts) for dy in yaws_deg]
    th = np.radians(np.arange(n_dir) * 360.0 / n_dir)
    th = np.where(th > np.pi, th - 2*np.pi, th)
    targets = r_eval * np.c_[np.cos(th), np.sin(th)]
    crit = np.abs(np.degrees(th)) <= crit_half + 1e-9

    def occluded(p, t):  # segment p->t crosses the rectangle interior?
        s = np.linspace(0.02, 1, 60)[:, None]
        q = p + s * (t - p)
        return np.any((np.abs(q[:, 0]) < L/2 - 1e-6) & (np.abs(q[:, 1]) < W/2 - 1e-6))

    a = np.zeros((len(poses), n_dir), bool)
    for pi_, (_, r, psi) in enumerate(poses):
        for d in range(n_dir):
            v = targets[d] - r
            ang = np.degrees(np.angle(np.exp(1j*(np.arctan2(v[1], v[0]) - psi))))
            a[pi_, d] = abs(ang) <= fov_half and np.linalg.norm(v) <= rmax and not occluded(r, targets[d])
    # effective (near-field) baseline: component of r_q - r_p perpendicular to line of sight from pair midpoint
    pairs, Bpqd = [], {}
    for p, q in itertools.combinations(range(len(poses)), 2):
        if poses[p][0] == poses[q][0]:
            continue  # same mount point
        both = np.where(a[p] & a[q])[0]
        if len(both) == 0:
            continue
        rp, rq = poses[p][1], poses[q][1]; base = rq - rp; mid = (rp + rq) / 2
        vals = {}
        for d in both:
            los = targets[d] - mid; los /= np.linalg.norm(los)
            vals[d] = abs(base[0]*los[1] - base[1]*los[0])
        pairs.append((p, q)); Bpqd[(p, q)] = vals
    k = np.where(crit, k_crit, 1)
    return dict(poses=poses, a=a, pairs=pairs, B=Bpqd, crit=crit, k=k, th=th, n_mount=len(pts))

def solve_F1(I, eps_cost, n_max=None, time_limit=600, relax=False):
    """max eta  s.t. sum x <= eps; coverage; A_d <= sum B s; sum_pq s_pqd <= 1; s <= x_p, x_q; eta <= A_d (d in C)."""
    P = len(I['poses']); C = np.where(I['crit'])[0]
    s_idx = [(pq, d) for pq in I['pairs'] for d in I['B'][pq] if I['crit'][d]]   # only critical d need pairs
    nS = len(s_idx); nA = len(C); nvar = P + nS + nA + 1
    rows, cols, vals, lb, ub = [], [], [], [], []; r = 0
    def add(coefs, lo, hi):
        nonlocal r
        for j, v in coefs: rows.append(r); cols.append(j); vals.append(v)
        lb.append(lo); ub.append(hi); r += 1
    add([(p, 1.0) for p in range(P)], -np.inf, eps_cost)                    # budget (unit cost)
    for d in range(len(I['th'])):                                            # coverage
        add([(p, 1.0) for p in np.where(I['a'][:, d])[0]], I['k'][d], np.inf)
    by_mount = {}
    for p, (m, _, _) in enumerate(I['poses']): by_mount.setdefault(m, []).append(p)
    for ps in by_mount.values(): add([(p, 1.0) for p in ps], -np.inf, 1)     # one yaw per mount point
    Apos = {d: P + nS + i for i, d in enumerate(C)}; eta = nvar - 1
    per_d = {d: [] for d in C}
    for j, ((p, q), d) in enumerate(s_idx):
        per_d[d].append(j)
        add([(P + j, 1.0), (p, -1.0)], -np.inf, 0); add([(P + j, 1.0), (q, -1.0)], -np.inf, 0)
    for d in C:
        add([(P + j, 1.0) for j in per_d[d]], -np.inf, 1)
        add([(Apos[d], 1.0)] + [(P + j, -I['B'][s_idx[j][0]][d]) for j in per_d[d]], -np.inf, 0)
        add([(eta, 1.0), (Apos[d], -1.0)], -np.inf, 0)
    A = coo_matrix((vals, (rows, cols)), shape=(r, nvar)).tocsr()
    cobj = np.zeros(nvar); cobj[eta] = -1.0
    integ = np.zeros(nvar); integ[:P + nS] = 0 if relax else 1
    bl = np.zeros(nvar); bu = np.r_[np.ones(P + nS), np.full(nA + 1, np.inf)]
    t = time.time()
    res = milp(cobj, constraints=LinearConstraint(A, lb, ub), integrality=integ, bounds=Bounds(bl, bu),
               options=dict(time_limit=time_limit, disp=False))
    return dict(eta=-res.fun if res.x is not None else None, x=None if res.x is None else res.x[:P],
                time=time.time() - t, nvar=nvar, ncon=r, nbin=P + nS, status=res.status,
                gap=getattr(res, 'mip_gap', None))

def solve_F2(I, eta_lvl, time_limit=600, relax=False):
    """min sum x  s.t. coverage; for each critical d: sum_{pq in Q_d, B_pqd>=eta} y_pq >= 1; y_pq <= x_p, x_q."""
    P = len(I['poses']); C = np.where(I['crit'])[0]
    good = [pq for pq in I['pairs'] if any(I['crit'][d] and b >= eta_lvl for d, b in I['B'][pq].items())]
    nY = len(good); nvar = P + nY
    rows, cols, vals, lb, ub = [], [], [], [], []; r = 0
    def add(coefs, lo, hi):
        nonlocal r
        for j, v in coefs: rows.append(r); cols.append(j); vals.append(v)
        lb.append(lo); ub.append(hi); r += 1
    for d in range(len(I['th'])):
        add([(p, 1.0) for p in np.where(I['a'][:, d])[0]], I['k'][d], np.inf)
    by_mount = {}
    for p, (m, _, _) in enumerate(I['poses']): by_mount.setdefault(m, []).append(p)
    for ps in by_mount.values(): add([(p, 1.0) for p in ps], -np.inf, 1)
    for j, (p, q) in enumerate(good):
        add([(P + j, 1.0), (p, -1.0)], -np.inf, 0); add([(P + j, 1.0), (q, -1.0)], -np.inf, 0)
    for d in C:
        cs = [(P + j, 1.0) for j, pq in enumerate(good) if I['B'][pq].get(d, -1) >= eta_lvl]
        if not cs: return dict(cost=None, time=0, nvar=nvar, ncon=r, status='infeasible-eta')
        add(cs, 1, np.inf)
    A = coo_matrix((vals, (rows, cols)), shape=(r, nvar)).tocsr()
    cobj = np.r_[np.ones(P), np.zeros(nY)]
    integ = np.zeros(nvar) if relax else np.r_[np.ones(P), np.zeros(nY)]   # y can stay continuous
    t = time.time()
    res = milp(cobj, constraints=LinearConstraint(A, lb, ub), integrality=integ, bounds=Bounds(0, 1),
               options=dict(time_limit=time_limit, disp=False))
    return dict(cost=res.fun if res.x is not None else None, x=None if res.x is None else res.x[:P],
                time=time.time() - t, nvar=nvar, ncon=r, nbin=P, status=res.status)
