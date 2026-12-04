"""Smart Urban Parking Allocation System  (CSC305A mini project)
Input -> Graph model -> Algorithm/Optimization -> Solution -> Output
Dijkstra, BFS, articulation points, min-cost flow, local search and simulated
annealing are all written from scratch (standard library only for the algorithms)."""
import argparse, heapq, json, math, os, random, time, csv
from collections import deque

# ---------------------------------------------------------------- demo city
DEMO = {
 "locations": ["North Gate","West Gate","South Gate","Central Plaza","Rail Station","City Hall",
               "Market Square","Hospital","University","Stadium","Old Town","Tech Park",
               "Riverside Mall","Harbour"],
 "roads": [[0,3,2.0],[0,5,1.6],[0,11,2.4],[1,3,2.2],[1,10,1.5],[1,8,2.6],[2,3,2.1],[2,9,1.8],
           [2,13,2.7],[3,4,0.9],[3,5,0.8],[3,6,1.0],[4,6,0.7],[4,7,1.3],[5,10,1.1],[5,11,1.2],
           [6,7,0.9],[6,12,1.4],[7,9,1.7],[8,10,1.3],[9,12,1.5],[12,13,1.8],[10,3,1.2]],
 "gates": [0,1,2],
 "lots": [{"name":"Central Garage","node":3,"capacity":8,"price":6.0},
          {"name":"Station Park","node":4,"capacity":6,"price":5.0},
          {"name":"Market Lot","node":6,"capacity":5,"price":3.0},
          {"name":"Hospital Deck","node":7,"capacity":6,"price":4.0},
          {"name":"Campus Lot","node":8,"capacity":7,"price":2.0},
          {"name":"Stadium Ground","node":9,"capacity":8,"price":1.0},
          {"name":"Riverside Mall","node":12,"capacity":6,"price":3.0}],
 "destinations": [{"node":4,"drivers":10},{"node":5,"drivers":8},{"node":6,"drivers":8},
                  {"node":7,"drivers":6},{"node":8,"drivers":8},{"node":10,"drivers":6},
                  {"node":11,"drivers":6}],
 "params": {"drive_min_per_km":3.0,"walk_min_per_km":12.0,"price_min_per_euro":2.0,
            "unparked_penalty":90.0,"max_stay_hours":4,"seed":7}
}

# ---------------------------------------------------------------- graph model
class RoadNetwork:
    def __init__(self, names, roads):
        self.names, self.n = names, len(names)
        self.adj = [[] for _ in range(self.n)]
        self.edges = []
        for u, v, w in roads:
            if w <= 0: raise ValueError("road length must be positive")
            if not (0 <= u < self.n and 0 <= v < self.n): raise ValueError("bad node id")
            self.adj[u].append((v, w)); self.adj[v].append((u, w)); self.edges.append((u, v, w))
    def dijkstra(self, s):
        dist = [math.inf]*self.n; prev = [-1]*self.n; dist[s] = 0.0; pq = [(0.0, s)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]: continue
            for v, w in self.adj[u]:
                if d+w < dist[v]-1e-12: dist[v] = d+w; prev[v] = u; heapq.heappush(pq, (d+w, v))
        return dist, prev
    @staticmethod
    def path(prev, t):
        p = []
        while t != -1: p.append(t); t = prev[t]
        return p[::-1]
    def reachable(self, s, banned=None):
        seen = {s}; q = deque([s])
        while q:
            u = q.popleft()
            for v, _ in self.adj[u]:
                if v != banned and v not in seen: seen.add(v); q.append(v)
        return seen
    def connected(self): return len(self.reachable(0)) == self.n
    def articulation_points(self):
        out = []
        for x in range(self.n):
            s = 0 if x != 0 else 1
            if len(self.reachable(s, banned=x)) < self.n-1: out.append(x)
        return out
    def cyclomatic(self): return len(self.edges)-self.n+1
    def matrix(self):
        M = [[0.0]*self.n for _ in range(self.n)]
        for u, v, w in self.edges: M[u][v] = M[v][u] = w
        return M

# ---------------------------------------------------------------- instance
class Instance:
    def __init__(self, cfg, n_drivers=None):
        self.cfg = cfg; p = cfg["params"]; self.p = p
        self.G = RoadNetwork(cfg["locations"], cfg["roads"])
        if not self.G.connected(): raise ValueError("road network is not connected")
        self.lots = cfg["lots"]; self.L = len(self.lots)
        self.cap = [l["capacity"] for l in self.lots]
        self.price = [l["price"] for l in self.lots]
        rng = random.Random(p["seed"]); drv = []
        for d in cfg["destinations"]:
            for _ in range(d["drivers"]):
                drv.append((rng.choice(cfg["gates"]), d["node"], rng.randint(1, p["max_stay_hours"])))
        rng.shuffle(drv)                       # arrival order = list order
        if n_drivers is not None:
            while len(drv) < n_drivers:
                d = rng.choice(cfg["destinations"]); drv.append((rng.choice(cfg["gates"]), d["node"], rng.randint(1,p["max_stay_hours"])))
            drv = drv[:n_drivers]
        self.drivers = drv; self.N = len(drv)
        self.sp = {}
        for s in set(cfg["gates"]) | {l["node"] for l in self.lots}:
            self.sp[s] = self.G.dijkstra(s)
        self.pen = p["unparked_penalty"]
        self.evals = 0
        self.cost = [[self._c(i, j) for j in range(self.L)] + [self.pen] for i in range(self.N)]
    def drive(self, g, j): return self.sp[g][0][self.lots[j]["node"]]
    def walk(self, j, dest): return self.sp[self.lots[j]["node"]][0][dest]
    def _c(self, i, j):
        g, dest, h = self.drivers[i]; p = self.p
        return (p["drive_min_per_km"]*self.drive(g, j) + p["walk_min_per_km"]*self.walk(j, dest)
                + p["price_min_per_euro"]*self.price[j]*h)
    def total(self, a): return sum(self.cost[i][a[i]] for i in range(self.N))
    def feasible(self, a):
        load = [0]*(self.L+1)
        for x in a: load[x] += 1
        return all(load[j] <= self.cap[j] for j in range(self.L))
    def metrics(self, a):
        parked = [i for i in range(self.N) if a[i] < self.L]
        n = len(parked) or 1
        drive = sum(self.drive(self.drivers[i][0], a[i]) for i in parked)
        walk = sum(self.walk(a[i], self.drivers[i][1]) for i in parked)
        fee = sum(self.price[a[i]]*self.drivers[i][2] for i in parked)
        load = [0]*(self.L+1)
        for x in a: load[x] += 1
        return {"total_cost": self.total(a), "avg_cost": self.total(a)/self.N, "parked": len(parked),
                "unparked": self.N-len(parked), "avg_drive_km": drive/n, "avg_walk_km": walk/n,
                "max_walk_km": max([self.walk(a[i], self.drivers[i][1]) for i in parked] or [0]),
                "revenue": fee, "load": load[:self.L],
                "util": sum(load[:self.L])/sum(self.cap),
                "util_spread": max(load[j]/self.cap[j] for j in range(self.L)) - min(load[j]/self.cap[j] for j in range(self.L))}

# ---------------------------------------------------------------- solvers
def initial_fcfs(I):
    """Naive baseline: arrival order, nearest lot to the destination that still has space."""
    free = I.cap[:]; a = []
    for i in range(I.N):
        dest = I.drivers[i][1]
        for j in sorted(range(I.L), key=lambda j: I.walk(j, dest)):
            if free[j] > 0: free[j] -= 1; a.append(j); break
        else: a.append(I.L)
    return a

def local_search(I, a0):
    a = a0[:]; load = [0]*(I.L+1)
    for x in a: load[x] += 1
    c = I.cost; it = 0; ev = 0; trace = [I.total(a)]
    while True:
        best, mv = -1e-9, None
        for i in range(I.N):
            for j in range(I.L+1):
                if j == a[i] or (j < I.L and load[j] >= I.cap[j]): continue
                ev += 1; d = c[i][j]-c[i][a[i]]
                if d < best: best, mv = d, ("move", i, j)
        for i in range(I.N):
            for k in range(i+1, I.N):
                if a[i] == a[k]: continue
                ev += 1; d = c[i][a[k]]+c[k][a[i]]-c[i][a[i]]-c[k][a[k]]
                if d < best: best, mv = d, ("swap", i, k)
        if mv is None: break
        if mv[0] == "move":
            _, i, j = mv; load[a[i]] -= 1; load[j] += 1; a[i] = j
        else:
            _, i, k = mv; a[i], a[k] = a[k], a[i]
        it += 1; trace.append(I.total(a))
    return a, {"iterations": it, "evals": ev, "trace": trace}

def simulated_annealing(I, a0, seed=0, T0=20.0, alpha=0.995, steps=20000):
    rng = random.Random(seed); a = a0[:]; load = [0]*(I.L+1)
    for x in a: load[x] += 1
    cur = I.total(a); best, besta = cur, a[:]; T = T0; c = I.cost; ev = 0; trace = [cur]
    for s in range(steps):
        if rng.random() < 0.5:
            i = rng.randrange(I.N); j = rng.randrange(I.L+1)
            if j == a[i] or (j < I.L and load[j] >= I.cap[j]): continue
            ev += 1; d = c[i][j]-c[i][a[i]]
            if d <= 0 or rng.random() < math.exp(-d/T):
                load[a[i]] -= 1; load[j] += 1; a[i] = j; cur += d
        else:
            i, k = rng.randrange(I.N), rng.randrange(I.N)
            if a[i] == a[k]: continue
            ev += 1; d = c[i][a[k]]+c[k][a[i]]-c[i][a[i]]-c[k][a[k]]
            if d <= 0 or rng.random() < math.exp(-d/T): a[i], a[k] = a[k], a[i]; cur += d
        if cur < best-1e-9: best, besta = cur, a[:]
        T = max(T*alpha, 0.01)
        if s % 500 == 0: trace.append(best)
    return besta, {"evals": ev, "trace": trace}

def min_cost_flow(I):
    """Exact optimum: source -> drivers -> lots (+ overflow) -> sink, successive shortest
    augmenting paths (Bellman-Ford/SPFA). All driver->lot arcs have capacity 1."""
    N, L = I.N, I.L; S, T = 0, N+L+2
    V = T+1; g = [[] for _ in range(V)]
    def add(u, v, cap, cost):
        g[u].append([v, cap, cost, len(g[v])]); g[v].append([u, 0, -cost, len(g[u])-1])
    for i in range(N):
        add(S, 1+i, 1, 0)
        for j in range(L+1): add(1+i, 1+N+j, 1, I.cost[i][j])
    for j in range(L): add(1+N+j, T, I.cap[j], 0)
    add(1+N+L, T, N, 0)
    flow = 0; aug = 0
    while flow < N:
        dist = [math.inf]*V; dist[S] = 0; inq = [False]*V; par = [None]*V; q = deque([S])
        while q:
            u = q.popleft(); inq[u] = False
            for k, (v, cp, cs, _) in enumerate(g[u]):
                if cp > 0 and dist[u]+cs < dist[v]-1e-12:
                    dist[v] = dist[u]+cs; par[v] = (u, k)
                    if not inq[v]: inq[v] = True; q.append(v)
        if dist[T] == math.inf: break
        v = T
        while v != S:
            u, k = par[v]; g[u][k][1] -= 1; g[v][g[u][k][3]][1] += 1; v = u
        flow += 1; aug += 1
    a = [I.L]*N
    for i in range(N):
        for v, cp, cs, _ in g[1+i]:
            if 1+N <= v <= 1+N+L and cp == 0 and cs >= 0 and v != S: a[i] = v-1-N
    return a, {"augmentations": aug}

def timed(f, *args, reps=1, **kw):
    t = time.perf_counter()
    for _ in range(reps): r = f(*args, **kw)
    return r, (time.perf_counter()-t)/reps*1000

# ---------------------------------------------------------------- experiments
def run_all(I, sa_runs=10):
    res = {}
    a0 = initial_fcfs(I); res["initial"] = {"a": a0, "ms": 0}
    (a1, m1), t1 = timed(local_search, I, a0, reps=3); res["local"] = {"a": a1, "info": m1, "ms": t1}
    sas = []
    for s in range(sa_runs):
        (a, m), t = timed(simulated_annealing, I, a0, seed=s); sas.append((I.total(a), a, m, t))
    sas.sort(key=lambda x: x[0]); res["sa_all"] = [x[0] for x in sas]
    res["sa"] = {"a": sas[0][1], "info": sas[0][2], "ms": sum(x[3] for x in sas)/len(sas)}
    (ao, mo), to = timed(min_cost_flow, I); res["opt"] = {"a": ao, "info": mo, "ms": to}
    return res

def route(I, i, j):
    g = I.drivers[i][0]; node = I.lots[j]["node"]; dest = I.drivers[i][1]
    _, pr = I.sp[g]; d1 = RoadNetwork.path(pr, node)
    _, pl = I.sp[node]; d2 = RoadNetwork.path(pl, dest)
    return d1, d2

def console(I, R):
    nm = I.G.names; print("="*72); print("SMART URBAN PARKING ALLOCATION SYSTEM"); print("="*72)
    print(f"Graph: {I.G.n} vertices, {len(I.G.edges)} edges, {sum(w for *_,w in I.G.edges):.1f} km, "
          f"connected={I.G.connected()}, cyclomatic number={I.G.cyclomatic()}, "
          f"articulation points={[nm[x] for x in I.G.articulation_points()]}")
    print(f"Drivers: {I.N}   Lots: {I.L}   Total capacity: {sum(I.cap)}   Overflow penalty: {I.pen}")
    print("\nCost unit = equivalent minutes (drive 3/km, walk 12/km, fee 2 per euro)")
    print(f"{'Method':<22}{'Total':>9}{'Avg':>8}{'Parked':>8}{'Walk km':>9}{'Drive km':>9}{'ms':>9}")
    for k, lab in [("initial","Initial (FCFS nearest)"),("local","Local search"),("sa","Simulated annealing"),("opt","Min-cost flow optimum")]:
        m = I.metrics(R[k]["a"])
        print(f"{lab:<22}{m['total_cost']:>9.1f}{m['avg_cost']:>8.2f}{m['parked']:>8}{m['avg_walk_km']:>9.2f}{m['avg_drive_km']:>9.2f}{R[k]['ms']:>9.3f}")
    print("\nLot loads (initial / local search / optimum):")
    for j in range(I.L):
        print(f"  {I.lots[j]['name']:<16} cap {I.cap[j]}:  {I.metrics(R['initial']['a'])['load'][j]} / {I.metrics(R['local']['a'])['load'][j]} / {I.metrics(R['opt']['a'])['load'][j]}")
    print("\nSample routes (local search), first 6 drivers:")
    for i in range(6):
        j = R["local"]["a"][i]
        if j == I.L: print(f"  D{i+1}: not parked"); continue
        d1, d2 = route(I, i, j)
        print(f"  D{i+1}: {' > '.join(nm[x] for x in d1)} | park {I.lots[j]['name']} | walk {' > '.join(nm[x] for x in d2)}")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--input"); ap.add_argument("--export-input")
    ap.add_argument("--out", default="outputs"); args = ap.parse_args()
    if args.export_input:
        os.makedirs(os.path.dirname(args.export_input) or ".", exist_ok=True)
        json.dump(DEMO, open(args.export_input, "w"), indent=1); print("wrote", args.export_input); return
    cfg = json.load(open(args.input)) if args.input else DEMO
    I = Instance(cfg); R = run_all(I); console(I, R); os.makedirs(args.out, exist_ok=True)
    # sweep
    rows = []
    for n in [30, 40, 52, 60, 70, 80]:
        J = Instance(cfg, n); a0 = initial_fcfs(J); b, m = local_search(J, a0); o, _ = min_cost_flow(J)
        sa = [J.total(simulated_annealing(J, a0, seed=s)[0]) for s in range(5)]
        rows.append({"drivers": n, "initial": J.total(a0), "local": J.total(b), "sa_best": min(sa),
                     "sa_mean": sum(sa)/len(sa), "optimum": J.total(o), "unparked_opt": J.metrics(o)["unparked"]})
    with open(f"{args.out}/demand_sweep.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("\nDemand sweep (total cost):")
    for r in rows: print("  ", {k: round(v, 1) for k, v in r.items()})
    D = [[round(I.sp[l["node"]][0][d["node"]], 1) for d in cfg["destinations"]] for l in I.lots]
    with open(f"{args.out}/walk_matrix.csv", "w", newline="") as f: csv.writer(f).writerows(D)
    out = {k: {"assignment": R[k]["a"], **I.metrics(R[k]["a"]), "ms": R[k]["ms"]} for k in ["initial","local","sa","opt"]}
    out["sa_all_runs"] = R["sa_all"]; out["local_info"] = R["local"]["info"]; out["sweep"] = rows
    json.dump(out, open(f"{args.out}/results.json", "w"), indent=1)
    with open(f"{args.out}/assignment.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["driver","gate","destination","hours","initial","local_search","optimum"])
        for i in range(I.N):
            nmf = lambda j: I.lots[j]["name"] if j < I.L else "not parked"
            w.writerow([i+1, I.G.names[I.drivers[i][0]], I.G.names[I.drivers[i][1]], I.drivers[i][2],
                        nmf(R["initial"]["a"][i]), nmf(R["local"]["a"][i]), nmf(R["opt"]["a"][i])])

if __name__ == "__main__": main()
