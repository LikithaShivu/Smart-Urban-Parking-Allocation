"""Independent checks of parking_allocation.py against scipy."""
import numpy as np, itertools
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra as sp_dij, connected_components
from scipy.optimize import linear_sum_assignment
from parking_allocation import *
ok = 0; tot = 0
def check(name, cond):
    global ok, tot; tot += 1; ok += bool(cond); print(("PASS " if cond else "FAIL ") + name)
I = Instance(DEMO); G = I.G; R = run_all(I, sa_runs=5)
M = np.array(G.matrix()); ref = sp_dij(csr_matrix(M), directed=False)
mine = np.array([G.dijkstra(s)[0] for s in range(G.n)])
check("Dijkstra equals scipy on all 196 vertex pairs", np.allclose(mine, ref))
check("distance matrix is symmetric", np.allclose(mine, mine.T))
check("handshake lemma: degree sum = 2E", sum(len(a) for a in G.adj) == 2*len(G.edges))
nc, _ = connected_components(csr_matrix(M), directed=False)
check("connectivity matches scipy (1 component)", nc == 1 and G.connected())
aps = []
for x in range(G.n):
    keep = [v for v in range(G.n) if v != x]; k, _ = connected_components(csr_matrix(M[np.ix_(keep, keep)]), directed=False)
    if k > 1: aps.append(x)
check("articulation points match brute-force scipy removal", aps == G.articulation_points())
check("cyclomatic number E - V + C = 10", G.cyclomatic() == 23-14+1 == 10)
for d in range(0, 3):
    g, dest = I.drivers[d][0], I.drivers[d][1]; j = R["local"]["a"][d]
    if j < I.L:
        d1, d2 = route(I, d, j)
        s1 = sum(M[d1[k]][d1[k+1]] for k in range(len(d1)-1)); s2 = sum(M[d2[k]][d2[k+1]] for k in range(len(d2)-1))
        check(f"driver {d+1} route lengths equal reported distances", abs(s1-I.drive(g, j)) < 1e-9 and abs(s2-I.walk(j, dest)) < 1e-9)
# exact optimum via Hungarian on expanded slots
cols = [j for j in range(I.L) for _ in range(I.cap[j])] + [I.L]*I.N
C = np.array([[I.cost[i][j] for j in cols] for i in range(I.N)])
r, c = linear_sum_assignment(C); hung = C[r, c].sum()
check("min-cost flow optimum equals scipy Hungarian optimum", abs(hung-I.total(R["opt"]["a"])) < 1e-6)
for k in ["initial", "local", "sa", "opt"]:
    check(f"{k} solution respects every lot capacity", I.feasible(R[k]["a"]))
    check(f"{k} assigns every driver exactly once", len(R[k]["a"]) == I.N)
check("local search never worse than initial", I.total(R["local"]["a"]) <= I.total(R["initial"]["a"])+1e-9)
check("no heuristic beats the proven optimum", min(I.total(R[k]["a"]) for k in ["initial","local","sa"]) >= I.total(R["opt"]["a"])-1e-6)
a = R["local"]["a"]; load = [a.count(j) for j in range(I.L+1)]; imp = False
for i in range(I.N):
    for j in range(I.L+1):
        if j != a[i] and (j == I.L or load[j] < I.cap[j]) and I.cost[i][j] < I.cost[i][a[i]]-1e-9: imp = True
    for k in range(I.N):
        if a[i] != a[k] and I.cost[i][a[k]]+I.cost[k][a[i]] < I.cost[i][a[i]]+I.cost[k][a[k]]-1e-9: imp = True
check("local-search result is a true local optimum (no move or swap improves)", not imp)
m = I.metrics(a)
rec = sum(I.cost[i][a[i]] for i in range(I.N))
check("reported total cost recomputed independently", abs(rec-m["total_cost"]) < 1e-9)
check("parked + unparked = number of drivers", m["parked"]+m["unparked"] == I.N)
check("unparked drivers = demand - capacity when lots are full", m["unparked"] == I.N-sum(I.cap))
for n in [30, 52, 70]:
    J = Instance(DEMO, n); o, _ = min_cost_flow(J); cs = [j for j in range(J.L) for _ in range(J.cap[j])] + [J.L]*J.N
    CC = np.array([[J.cost[i][j] for j in cs] for i in range(J.N)]); rr, cc = linear_sum_assignment(CC)
    check(f"optimum matches Hungarian with {n} drivers", abs(CC[rr, cc].sum()-J.total(o)) < 1e-6)
def bad(f):
    try: f(); return False
    except ValueError: return True
import copy
c1 = copy.deepcopy(DEMO); c1["roads"][0][2] = -1
c2 = copy.deepcopy(DEMO); c2["roads"] = [r for r in c2["roads"] if 13 not in r[:2]]
c3 = copy.deepcopy(DEMO); c3["roads"][0][0] = 99
check("negative road length rejected", bad(lambda: Instance(c1)))
check("disconnected network rejected", bad(lambda: Instance(c2)))
check("invalid node id rejected", bad(lambda: Instance(c3)))
print(f"\n{ok} of {tot} checks passed")
