import csv, json
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, KeepTogether, Preformatted)
from parking_allocation import *
I = Instance(DEMO); R = run_all(I); nm = I.G.names
M = {k: I.metrics(R[k]["a"]) for k in ["initial","local","sa","opt"]}
sweep = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open("outputs/demand_sweep.csv"))]
NAVY = colors.HexColor("#1b2a49"); GREY = colors.HexColor("#eef1f4"); LINE = colors.HexColor("#9aa5ad")
body = ParagraphStyle("b", fontName="Times-Roman", fontSize=10.5, leading=14.5, alignment=TA_JUSTIFY, spaceAfter=6)
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=13, leading=16, spaceBefore=10, spaceAfter=5, textColor=NAVY)
h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=6, spaceAfter=3, textColor=NAVY)
cell = ParagraphStyle("c", fontName="Helvetica", fontSize=8.3, leading=10.3)
cellb = ParagraphStyle("cb", parent=cell, fontName="Helvetica-Bold")
cap = ParagraphStyle("cap", fontName="Times-Italic", fontSize=9, leading=11.5, alignment=TA_CENTER, spaceAfter=8, textColor=colors.HexColor("#333"))
bul = ParagraphStyle("bul", parent=body, leftIndent=14, bulletIndent=3, spaceAfter=3)
eq = ParagraphStyle("eq", parent=body, alignment=TA_CENTER, fontName="Times-Italic", spaceAfter=4, leading=16)
mono = ParagraphStyle("m", fontName="Courier", fontSize=7.2, leading=8.6)
P = lambda t, s=body: Paragraph(t, s)
def B(t): return Paragraph(t, bul, bulletText="\u2022")
def tbl(data, widths, head=True, align=None, fs=None):
    rows = [[Paragraph(str(c), cellb if (head and i == 0) else cell) if not hasattr(c, "wrap") else c for c in r] for i, r in enumerate(data)]
    t = Table(rows, colWidths=widths, repeatRows=1 if head else 0)
    st = [("GRID", (0,0), (-1,-1), 0.5, LINE), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
          ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3)]
    if head: st.append(("BACKGROUND", (0,0), (-1,0), GREY))
    t.setStyle(TableStyle(st)); return t
def fig(path, w, caption):
    from PIL import Image as PI
    iw, ih = PI.open(path).size
    return KeepTogether([Image(path, width=w, height=w*ih/iw), P(caption, cap)])
W = 170*mm

def footer(c, d):
    c.saveState(); c.setFont("Times-Italic", 9); c.setFillColor(colors.HexColor("#444"))
    c.drawString(20*mm, 10*mm, "CSC305: Graph Theory and Discrete Optimization"); c.drawRightString(190*mm, 10*mm, f"Page {d.page}")
    c.setStrokeColor(LINE); c.line(20*mm, 14*mm, 190*mm, 14*mm)
    c.setFont("Helvetica-Bold", 9); c.setFillColor(NAVY); c.drawString(20*mm, 286*mm, "RAMAIAH UNIVERSITY OF APPLIED SCIENCES")
    c.setFont("Helvetica", 8); c.drawRightString(190*mm, 286*mm, "Faculty of Engineering and Technology"); c.line(20*mm, 284*mm, 190*mm, 284*mm); c.restoreState()
doc = BaseDocTemplate("Smart_Urban_Parking_Allocation_Report.pdf", pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=22*mm, bottomMargin=20*mm,
                      title="Smart Urban Parking Allocation System", author="Lakshmi Ammu")
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(20*mm, 18*mm, 170*mm, 262*mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=footer)])
S = []
# ---------------------------------------------------------------- cover
S += [Spacer(1, 4*mm)]
info = [["Faculty of Engineering and Technology", "", "", ""],
        ["Ramaiah University of Applied Sciences", "", "", ""],
        ["Department", "Computer Science and Engineering", "Programme", "B. Tech in CSE/MC"],
        ["Semester/Batch", "05th /2024", "", ""],
        ["Course Code", "CSC305A", "Course Title", "Graph Theory and Discrete Optimization"],
        ["Course Leader", "Ms. Pallavi R Kumar, Ms. Madhushree and Dr. Hari Krishna S. M", "", ""]]
t = tbl(info, [32*mm, 58*mm, 28*mm, 52*mm], head=False)
t.setStyle(TableStyle([("SPAN",(0,0),(3,0)),("SPAN",(0,1),(3,1)),("SPAN",(1,5),(3,5)),("SPAN",(1,3),(3,3)),("ALIGN",(0,0),(-1,1),"CENTER"),("BACKGROUND",(0,0),(-1,1),GREY)]))
S += [t, Spacer(1, 5*mm)]
st = [["Assignment", "", "", ""], ["Register No.", "23ETCS002406", "Name of the Student", "Lakshmi Ammu"]]
t = tbl(st, [32*mm, 53*mm, 42*mm, 43*mm], head=False)
t.setStyle(TableStyle([("SPAN",(0,0),(3,0)),("ALIGN",(0,0),(-1,0),"CENTER"),("BACKGROUND",(0,0),(-1,0),GREY)]))
S += [t]
mk = [["Part A", "", "Marking Scheme", "Max Marks", "Examiner Marks"],
      ["", "A 1.1", "Report Documentation", "10", ""], ["", "A 1.2", "Demonstration and Presentation", "15", ""], ["", "A 1.3", "Viva", "5", ""],
      ["", "", "Total Assignment Marks", "30", ""]]
t2 = tbl(mk, [18*mm, 16*mm, 78*mm, 24*mm, 34*mm], head=False)
t2.setStyle(TableStyle([("SPAN",(0,0),(1,0)),("BACKGROUND",(0,0),(-1,0),GREY),("ALIGN",(3,0),(3,-1),"CENTER"),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold")]))
t = t2
S += [t, Spacer(1, 3*mm), Table([[""]], colWidths=[170*mm], rowHeights=[14*mm], style=[("BOX",(0,0),(-1,-1),0.5,LINE)]),
      P("<b>Signature of Examiner</b>", cell), Spacer(1, 10*mm)]
S += [P("<font name='Helvetica-Bold' size='22' color='#1b2a49'>Smart Urban Parking Allocation System</font>", ParagraphStyle("t", leading=27, alignment=TA_CENTER, spaceAfter=6)),
      P("<font name='Helvetica' size='11'>Graph Theory and Discrete Optimization: Mini Project Report (Part A)</font>", ParagraphStyle("t2", alignment=TA_CENTER, spaceAfter=3)),
      P("<font name='Helvetica' size='9.5' color='#555555'>CSC305A \u00b7 Domain: Urban Infrastructure (parking allocation) \u00b7 30 November 2026</font>", ParagraphStyle("t3", alignment=TA_CENTER, spaceAfter=10))]
S += [P("<b>Summary.</b> Fifty-two drivers arrive at three city gates and want to reach seven destinations, but the seven lots hold only 46 cars. A naive first-come, nearest-lot rule costs "
        f"{M['initial']['total_cost']:.1f} generalized minutes. Local search over reassignments and swaps cuts this to {M['local']['total_cost']:.1f}, "
        f"which is {100*(1-M['local']['total_cost']/M['initial']['total_cost']):.1f}% lower, and matches the proven optimum from a minimum-cost network flow. "
        "The report also shows where the heuristics fall just short (demand sweep), and what the cheaper allocation costs the city in parking revenue.", body)]
S += [P("<b>Please note:</b>", cell)]
for i, x in enumerate(["Documental evidence for all the components/parts of the assessment are attached to this report in order (Appendix A: run log; Appendix B: program listing).",
                       "The soft copy assignment (PDF) and presentation (PPT) must be submitted in the RUAS portal (no physical copy required).",
                       "Deadline for submission: 20th Nov 2026, 12:55 PM. Submission after the due date is not permitted.",
                       "All sources used are referenced in the text and listed at the end."], 1):
    S.append(Paragraph(x, ParagraphStyle("n", parent=cell, fontSize=8.6, leading=11, leftIndent=12), bulletText=f"{i}."))
S.append(PageBreak())

# ---------------------------------------------------------------- 1
S += [P("1. Problem Definition", h1),
      P("Drivers who cannot find a free space circle the block, burning fuel and time. Shoup's study of cruising for parking [1] shows that this search traffic is a real share of urban congestion, "
        "and the cost grows when cheap, well-placed spaces are full while others sit empty. A city that knows where drivers enter and where they are going could instead tell each of them which lot to use."),
      P("This project decides, for every arriving driver, <b>which parking lot to send them to</b>, so that the total of driving time, walking time and parking fee across all drivers is as small as possible, "
        "while no lot is filled beyond its capacity."),
      P("<b>Why a graph.</b> The city is a road network: junctions and destinations are vertices and roads are edges weighted by length in km. "
        "How far a lot is from a driver's gate, and from the driver's destination, is a shortest road distance, not a straight-line distance."),
      P("<b>Why optimization.</b> The cheapest lots are far from the centre, and the closest lots are the most expensive and fill first. "
        f"With {I.N} drivers and {I.L} lots plus a 'not parked' option there are {I.L+1}<super>{I.N}</super> possible assignments, and the lots hold {sum(I.cap)} cars for {I.N} drivers, "
        f"so {I.N-sum(I.cap)} drivers must be turned away. Choosing <i>who</i> is turned away is part of the decision."),
      P("<b>Scope.</b> The demonstration city is hypothetical (14 locations, 23 roads, 7 lots, 52 drivers). The program reads any city from a JSON file, so real data can replace it without code changes.")]
# ---------------------------------------------------------------- 2
p = I.p
S += [P("2. Problem Formulation", h1),
      P("The task is a capacitated assignment problem on a road graph, a form of the classical assignment problem [2] and a minimum-cost flow problem [3]. Each driver is assigned to exactly one lot or to the overflow option 'not parked'."),
      P("Inputs (read from data/city_input.json)", h2),
      tbl([["Input", "Demonstration value"],
           ["Road locations (vertices)", "14: 3 entry gates, 7 destinations, 7 parking lots (some coincide), junctions"],
           ["Road segments (weighted edges, km)", f"23, total {sum(w for *_,w in I.G.edges):.1f} km"],
           ["Drivers (arrival order)", "52: each has an entry gate, a destination and a stay of 1 to 4 hours"],
           ["Parking lots", "7, capacity 5 to 8 (46 spaces in total), fee EUR 1 to 6 per hour"],
           ["Time conversion", "drive 3 min/km, walk 12 min/km, fee 2 min per EUR (value of time)"],
           ["Overflow penalty P", "90 min for a driver who cannot be parked"]], [62*mm, 108*mm]), Spacer(1, 3*mm),
      P("<b>Decision variables.</b> x<sub>ij</sub> = 1 if driver i is sent to lot j (j = 1..7), and x<sub>i0</sub> = 1 if driver i is not parked. An assignment is feasible when each driver has exactly one choice and no lot exceeds its capacity."),
      P("<b>Expected outputs.</b> (1) The lot for every driver. (2) Total and average cost, drivers parked and turned away, average and worst walking distance, and fee revenue. "
        "(3) The shortest road route each driver drives and walks. (4) A comparison of the initial, local-search and annealing solutions against the proven optimum. (5) Computational effort and a demand sensitivity study.")]
# ---------------------------------------------------------------- 3
S += [P("3. Graph Representation", h1),
      P("The road network is a weighted, undirected graph G = (V, E, w) with |V| = 14 vertices and |E| = 23 edges. Each vertex is a junction or landmark and each edge is a two-way road with length w(u, v) in km. "
        "Vertices also carry roles: entry gate, destination (with a number of drivers), or parking lot (with capacity and hourly fee)."),
      P("Vertices", h2)]
roles = []
lotby = {l["node"]: (k, l) for k, l in enumerate(I.lots)}; dst = {d["node"]: d["drivers"] for d in DEMO["destinations"]}
for v in range(14):
    r1 = "Entry gate" if v in DEMO["gates"] else "-"; r2 = f"{dst[v]} drivers" if v in dst else "-"
    r3 = f"P{lotby[v][0]+1}: cap {lotby[v][1]['capacity']}, EUR {lotby[v][1]['price']:.0f}/h" if v in lotby else "-"
    roles.append([v, nm[v], r1, r2, r3])
S += [tbl([["Id", "Location", "Gate", "Destination demand", "Parking lot"]] + roles, [12*mm, 38*mm, 24*mm, 40*mm, 56*mm]), Spacer(1, 3*mm), P("Edges (road length in km)", h2)]
E = I.G.edges; half = (len(E)+1)//2; rows = []
for k in range(half):
    a = E[k]; b = E[k+half] if k+half < len(E) else None
    rows.append([f"{a[0]} - {a[1]}", a[2], f"{b[0]} - {b[1]}" if b else "", b[2] if b else ""])
S += [tbl([["Road", "km", "Road", "km"]] + rows, [42*mm, 43*mm, 42*mm, 43*mm]), Spacer(1, 2*mm),
      P("The program stores the graph as an adjacency list, which Dijkstra's algorithm and the breadth-first search traverse, and can print the adjacency matrix for inspection. The road map appears in Figure 1."),
      fig("outputs/fig1_network.png", 160*mm, "Figure 1. The demonstration road network. Orange triangles are entry gates, blue circles are destinations with their driver counts, green squares are parking lots (capacity and hourly fee shown). Edge labels are road lengths in km.")]
# ---------------------------------------------------------------- 4
art = I.G.articulation_points()
S += [P("4. Graph Theory Concepts Used", h1),
      P("Seven concepts from the course (definitions as in [4]) are used. Each does a job in the solution rather than appearing as a definition."),
      tbl([["Concept", "How it is used in this problem", "Result on the demonstration city"],
           ["1. Graph representation", "An adjacency list holds the roads for the algorithms; the adjacency matrix is printed for inspection.", "14 x 14 matrix with 46 non-zero entries (two per road)"],
           ["2. Weighted, undirected graph", "Edge weights are road lengths, so distance means km of driving or walking. Roads are two-way, so one run per source serves both directions.", "23 edges, 35.7 km; degrees sum to 46 = 2 x 23 (handshake lemma)"],
           ["3. Shortest paths (Dijkstra [5])", "Gives the drive distance from each gate to each lot and the walk distance from each lot to each destination. Every cost in the objective comes from these distances; routes are rebuilt from predecessor pointers.", "10 runs (3 gates + 7 lots) feed a 52 x 8 cost matrix"],
           ["4. Connectivity (BFS) and articulation points", "Confirms every gate can reach every lot (otherwise a distance would be infinite). Removing each junction in turn finds single points of failure.", f"1 connected component; one articulation point: {nm[art[0]]}"],
           ["5. Cycles", "The cyclomatic number E - V + C counts independent loops, a measure of route redundancy: a closed road elsewhere does not strand a lot.", "23 - 14 + 1 = 10 independent cycles"],
           ["6. Bipartite matching", "Drivers form one side and lots (expanded to individual spaces) the other; an assignment is a matching of drivers to spaces with edge cost c(i, j).", "52 drivers matched to 46 spaces + 6 overflow slots"],
           ["7. Network flow", "Source, drivers, lots, sink with capacities 1 and capacity of each lot. A minimum-cost maximum flow gives the exact optimal assignment and serves as the benchmark.", "52 augmenting paths; cost equals the optimum, verified against the Hungarian method"]],
          [32*mm, 85*mm, 53*mm]), Spacer(1, 2*mm),
      P("Concepts 3, 4, 6 and 7 drive the optimization directly: distances define the costs, connectivity shows they are all finite, and matching and flow give the structure and the exact yardstick. Concepts 1, 2 and 5 describe and validate the model. "
        f"The articulation point matters in practice: every route between the western gates and the eastern lots passes through {nm[art[0]]}, so closing it would split the network.")]
# ---------------------------------------------------------------- 5
S += [P("5. Objective and Constraints", h1),
      P("The cost of sending driver i, who enters at gate g<sub>i</sub>, is bound for destination t<sub>i</sub> and stays h<sub>i</sub> hours, to lot j (with fee \u03c0<sub>j</sub> per hour) is measured in equivalent minutes:"),
      P("c<sub>ij</sub> = \u03b1 \u00b7 d(g<sub>i</sub>, p<sub>j</sub>) + \u03b2 \u00b7 d(p<sub>j</sub>, t<sub>i</sub>) + \u03b3 \u00b7 \u03c0<sub>j</sub> \u00b7 h<sub>i</sub>,   c<sub>i0</sub> = P", eq),
      P("Here d is the shortest road distance from Dijkstra, p<sub>j</sub> is the vertex of lot j, \u03b1 = 3 min/km (driving), \u03b2 = 12 min/km (walking, four times slower), \u03b3 = 2 min per EUR, and P = 90 min. "
        "Walking is weighted heavily because a driver will accept a longer drive to avoid a long walk, and the fee term uses the stay length so that a long stay in an expensive lot is penalised more."),
      P("Objective and constraints", h2),
      P("minimize  \u03a3<sub>i</sub> \u03a3<sub>j=0..7</sub> c<sub>ij</sub> x<sub>ij</sub>", eq),
      P("subject to   \u03a3<sub>j=0..7</sub> x<sub>ij</sub> = 1 for every driver i;   \u03a3<sub>i</sub> x<sub>ij</sub> \u2264 cap<sub>j</sub> for every lot j = 1..7;   x<sub>ij</sub> \u2208 {0, 1}", eq),
      P(f"The overflow penalty (90) is higher than the cost of almost every real option, so the optimizer parks as many drivers as there are spaces ({sum(I.cap)}) and chooses the {I.N-sum(I.cap)} drivers to turn away by the damage each would cause. "
        "The weights are inputs, not constants: changing \u03b2 or \u03b3 changes the allocation.")]
# ---------------------------------------------------------------- 6
S += [P("6. Proposed Algorithm and Approach", h1),
      P("The program follows the pipeline Input, Graph model, Algorithm, Solution, Output:"),
      B("<b>Input:</b> read the city from JSON and validate it (positive road lengths, valid node ids, connected network)."),
      B("<b>Graph model:</b> build the adjacency list; run Dijkstra from each gate and lot; build the 52 x 8 cost matrix."),
      B("<b>Initial solution (first-come, nearest lot).</b> Drivers are served in arrival order; each takes the lot closest to the destination that still has space. This is feasible but ignores fees, driving distance and who needs a space most, so it is the 'before' picture that the optimizers must beat."),
      B("<b>Local search.</b> From the initial solution, examine every neighbour reachable by one move: send one driver to another lot with free space (or to 'not parked'), or swap the lots of two drivers. Take the best improving move and repeat until none improves, which is a local optimum [6]. "
        "Swaps are essential because every lot is full, so single moves are blocked."),
      B("<b>Simulated annealing.</b> A randomized version of the same two moves that sometimes accepts a worse move with probability exp(-\u0394/T), with T falling from 20 by 0.5% per step over 20,000 steps. It can leave local optima that local search cannot [7]. Ten seeds were run."),
      B("<b>Exact benchmark (minimum-cost flow).</b> Successive shortest augmenting paths on the flow network of concept 7. It returns the proven optimum and is used as a yardstick."),
      P("Why these methods. The cost is cheap to update after a move (only the changed drivers' terms), so local search and annealing can evaluate tens of thousands of neighbours quickly, and every step can be explained and reproduced. "
        "Because the cost here is linear in the assignment, the flow benchmark is exact. Heuristics matter when the model grows beyond that, for example with congestion that makes a lot's cost rise as it fills, which flow cannot handle directly (see Limitations).")]
# ---------------------------------------------------------------- 7
S += [P("7. Program Implementation", h1),
      P("The program is a console application in Python 3. Dijkstra, breadth-first search, the articulation test, local search, simulated annealing and minimum-cost flow are written from scratch; matplotlib [8] draws the figures and SciPy [9] is used only in the independent verification."),
      tbl([["Part", "Role"],
           ["parking_allocation.py", "Input loading and validation, graph model, Dijkstra and connectivity routines, cost matrix, the four solvers, console report, CSV and JSON outputs"],
           ["data/city_input.json", "The demonstration city: locations, roads, gates, lots, destinations, parameters"],
           ["verify.py", "30 independent checks against SciPy"],
           ["make_figures.py", "Produces the four figures"],
           ["outputs/", "run_log.txt, verify_log.txt, results.json, assignment.csv, walk_matrix.csv, demand_sweep.csv, four figures"]], [48*mm, 122*mm]),
      Spacer(1, 2*mm),
      P("Main building blocks: RoadNetwork (adjacency list, dijkstra, reachable, articulation_points, cyclomatic), Instance (drivers, cost matrix, metrics), and the functions initial_fcfs, local_search, simulated_annealing and min_cost_flow."),
      P("How to run:", h2),
      Preformatted("python3 parking_allocation.py --export-input data/city_input.json   # write the input file\npython3 parking_allocation.py --input data/city_input.json    # run on that file\npython3 verify.py                                             # run the 30 checks\npython3 make_figures.py                                       # redraw the figures", mono),
      Spacer(1, 3*mm),
      P("<b>Verification.</b> All 30 checks pass. They confirm that Dijkstra matches SciPy on all 196 vertex pairs, that connectivity and articulation points match a brute-force removal test, that reconstructed routes sum to the reported distances, "
        "that the flow optimum equals the Hungarian-method optimum at 52 drivers and at two other demand levels, that every solution respects every lot capacity and assigns every driver once, that the local-search result is a true local optimum, "
        "that the reported cost is recomputed independently, and that malformed input (negative road length, disconnected network, bad node id) is rejected.")]
# ---------------------------------------------------------------- 8
dn = [nm[d["node"]] for d in DEMO["destinations"]]
walk = [[f"P{j+1} {I.lots[j]['name']}"] + [f"{I.walk(j, d['node']):.1f}" for d in DEMO["destinations"]] for j in range(I.L)]
drive = [[nm[g]] + [f"{I.drive(g, j):.1f}" for j in range(I.L)] for g in DEMO["gates"]]
S += [P("8. Results", h1),
      P("Shortest road distances from Dijkstra. Walk distance (km) from each lot to each destination:"),
      tbl([["Lot"] + dn] + walk, [38*mm] + [18.9*mm]*7), Spacer(1, 3*mm),
      P("Drive distance (km) from each gate to each lot:"),
      tbl([["Gate"] + [f"P{j+1}" for j in range(I.L)]] + drive, [38*mm] + [18.9*mm]*7), Spacer(1, 3*mm)]
ua = [i for i in range(I.N) if R["local"]["a"][i] == I.L]; ui = [i for i in range(I.N) if R["initial"]["a"][i] == I.L]
S += [P(f"<b>Initial solution.</b> The first 46 arrivals fill every lot; the last six (drivers {', '.join(str(i+1) for i in ui)}) are turned away purely because they arrived late. Total cost {M['initial']['total_cost']:.1f}."),
      P(f"<b>Local-search solution.</b> Starting from that allocation, local search made 21 improving moves (33 of the 52 drivers ended up in a different lot) and stopped at a local optimum after examining 26,950 neighbours. "
        f"Cost fell from {M['initial']['total_cost']:.1f} to {M['local']['total_cost']:.1f}. The turned-away drivers are now {', '.join(str(i+1) for i in ua)}: "
        "four of the six Tech Park drivers (who have no lot nearby), one Old Town driver and one University driver, all with long stays. The algorithm sends away those for whom parking is expensive to provide and uses the freed spaces for drivers with short walks."),
      P("<b>Simulated annealing.</b> Seven of ten runs reached the same cost, 2228.6; the others ended at 2232.5 (two runs) and 2238.5 (one run)."),
      P("<b>Exact optimum.</b> The flow benchmark gives 2228.6, identical to local search. All lots are full in every solution (46 of 46 spaces used), so what changes is who parks where, not how many park."),
      Spacer(1, 2*mm), P("Sample assignments for the first ten drivers (local-search solution):", h2)]
rows = [["Driver", "Gate", "Destination", "Hrs", "Initial lot", "Local-search lot", "Route driven | walked"]]
for i in range(10):
    j = R["local"]["a"][i]; jo = R["initial"]["a"][i]
    if j < I.L:
        d1, d2 = route(I, i, j); rt = " > ".join(nm[x] for x in d1) + " | " + (" > ".join(nm[x] for x in d2) if len(d2) > 1 else "0 km")
    else: rt = "not parked"
    rows.append([i+1, nm[I.drivers[i][0]], nm[I.drivers[i][1]], I.drivers[i][2], I.lots[jo]["name"] if jo < I.L else "not parked", I.lots[j]["name"] if j < I.L else "not parked", rt])
S += [tbl(rows, [13*mm, 20*mm, 25*mm, 10*mm, 27*mm, 27*mm, 47*mm]), Spacer(1, 4*mm),
      fig("outputs/fig2_destination_cost.png", 140*mm, "Figure 2. Average cost per driver by destination, initial against local search. Costs fall at six of seven destinations; Tech Park, which has no lot nearby, rises slightly.")]
# ---------------------------------------------------------------- 9
mi, ml, ms, mo = M["initial"], M["local"], M["sa"], M["opt"]
pc = lambda a, b: f"{100*(a-b)/a:.1f}%"
S += [P("9. Comparison of Solutions", h1),
      P(f"Local search beats the initial allocation by {pc(mi['total_cost'], ml['total_cost'])} in total cost ({mi['total_cost']:.1f} against {ml['total_cost']:.1f}) with the same number of drivers parked, and it reaches the proven optimum."),
      tbl([["Metric", "Initial (FCFS nearest)", "Local search", "Simulated annealing (best of 10)", "Optimum (flow)"],
           ["Total cost (min-equivalent)", f"{mi['total_cost']:.1f}", f"{ml['total_cost']:.1f}", f"{ms['total_cost']:.1f}", f"{mo['total_cost']:.1f}"],
           ["Average cost per driver", f"{mi['avg_cost']:.2f}", f"{ml['avg_cost']:.2f}", f"{ms['avg_cost']:.2f}", f"{mo['avg_cost']:.2f}"],
           ["Drivers parked / turned away", "46 / 6", "46 / 6", "46 / 6", "46 / 6"],
           ["Average walk (km)", f"{mi['avg_walk_km']:.2f}", f"{ml['avg_walk_km']:.2f}", f"{ms['avg_walk_km']:.2f}", f"{mo['avg_walk_km']:.2f}"],
           ["Worst walk (km)", f"{mi['max_walk_km']:.1f}", f"{ml['max_walk_km']:.1f}", f"{ms['max_walk_km']:.1f}", f"{mo['max_walk_km']:.1f}"],
           ["Average drive (km)", f"{mi['avg_drive_km']:.2f}", f"{ml['avg_drive_km']:.2f}", f"{ms['avg_drive_km']:.2f}", f"{mo['avg_drive_km']:.2f}"],
           ["Fee revenue (EUR)", f"{mi['revenue']:.0f}", f"{ml['revenue']:.0f}", f"{ms['revenue']:.0f}", f"{mo['revenue']:.0f}"],
           ["Lot utilisation", "100%", "100%", "100%", "100%"]], [44*mm, 32*mm, 28*mm, 36*mm, 30*mm]),
      Spacer(1, 3*mm),
      P("Three comparisons matter:"),
      B(f"<b>Local search against initial:</b> cost down {mi['total_cost']-ml['total_cost']:.1f} (17.4%). Average walk falls from {mi['avg_walk_km']:.2f} to {ml['avg_walk_km']:.2f} km (24% shorter) and average drive from {mi['avg_drive_km']:.2f} to {ml['avg_drive_km']:.2f} km. The six unavoidable turn-aways add 540 to every total, so excluding them the cost of parked drivers falls from 2157.8 to 1688.6, or 21.7%."),
      B("<b>Local search against the optimum:</b> no gap at 52 drivers. Annealing averaged 2230.4 over ten runs, 0.08% above the optimum."),
      B(f"<b>The trade-off.</b> Fee revenue falls from EUR {mi['revenue']:.0f} to EUR {ml['revenue']:.0f} (27% lower), because drivers are steered to cheaper lots such as Stadium Ground (29 paid hours against 17 initially) and away from Central Garage (11 against 26). "
        "The best allocation for drivers is not the best for the city's income, and a revenue term could be added to the objective."),
      fig("outputs/fig4_convergence.png", 125*mm, "Figure 3. Convergence. Local search falls steadily over 21 iterations; the best annealing run reaches the optimum after about 3,500 steps.")]
# ---------------------------------------------------------------- 10
S += [P("10. Analysis", h1),
      P("Solution quality. At the base demand the ordering is initial (2697.8), then local search, annealing and flow, which tie at 2228.6. Local search closes 100% of the gap between the initial allocation and the optimum."),
      P("Constraints. All four solutions are feasible: every lot is at or below capacity and every driver has exactly one assignment. Capacity is the binding constraint, since all 46 spaces are used, which is why swaps rather than single moves drive the improvement."),
      P("Computational effort. Evaluation counts are exact; runtimes are means on one machine, so only the ratios matter."),
      tbl([["Algorithm", "Cost evaluations", "Mean runtime (ms)", "Growth"],
           ["Initial (FCFS)", "0", "< 0.01", "O(N L log L) sort per driver"],
           ["Local search", "26,950 (21 iterations)", "3.6", "O(I (N L + N<super>2</super>)), I iterations"],
           ["Simulated annealing", "about 9,800 per run (20,000 steps)", "11.6", "O(steps), fixed by the cooling schedule"],
           ["Min-cost flow", "52 augmenting paths", "5.6", "O(N \u00b7 V \u00b7 E) with Bellman-Ford style search"]], [34*mm, 48*mm, 32*mm, 56*mm]),
      Spacer(1, 2*mm),
      P("Dijkstra adds a one-off cost of 10 runs of O((V + E) log V) on 14 vertices and 23 edges. On this small instance the exact flow is as fast as the heuristics, so the heuristics are not chosen for speed here. "
        "Their value is flexibility: they work unchanged with any cost function, while flow requires costs that are linear in the assignment."),
      P("Demand sensitivity. The same methods were rerun with 30 to 80 drivers on the same lots.")]
rows = [["Drivers", "Initial", "Local search", "Annealing (mean of 5)", "Optimum", "Turned away", "Gap to optimum", "Gain vs initial"]]
for r in sweep:
    rows.append([int(r["drivers"]), f"{r['initial']:.1f}", f"{r['local']:.1f}", f"{r['sa_mean']:.1f}", f"{r['optimum']:.1f}", int(r["unparked_opt"]),
                 f"{100*(r['local']-r['optimum'])/r['optimum']:.2f}%", f"{100*(r['initial']-r['local'])/r['initial']:.1f}%"])
S += [tbl(rows, [15*mm, 19*mm, 20*mm, 25*mm, 20*mm, 20*mm, 26*mm, 25*mm]), Spacer(1, 3*mm),
      fig("outputs/fig3_sweep.png", 150*mm, "Figure 4. Left: total cost against number of drivers. Right: gap above the optimum for local search and annealing."),
      P("Local search stays within 0.5% of the optimum at every level and is exact at 52 and 60 drivers. Its largest gap, 0.48%, comes at 70 drivers, where annealing (0.17%) does better. "
        "Annealing is not uniformly better: at 30 drivers its mean is 0.63% above the optimum against 0.24% for local search, so its randomness costs accuracy when the problem is small and easy. "
        "The improvement over the naive start grows from 5.2% at 30 drivers (spare capacity) to 18.2% at 60 (scarce capacity), then eases as turn-aways dominate the cost.")]
# ---------------------------------------------------------------- 11
S += [P("11. Limitations", h1),
      P("The results show that the method works, not that these exact allocations should be used, for these reasons:"),
      B("<b>Invented data.</b> Road lengths, demand, capacities and fees belong to a hypothetical city. Real use needs measured demand and real road data, which the JSON format is designed to accept."),
      B("<b>Static, one-shot model.</b> All 52 drivers are known in advance and stay for fixed hours. A real system receives requests one at a time, with no knowledge of later arrivals, and spaces free up as cars leave. An online or rolling-horizon version would be the next step."),
      B("<b>Linear cost, no congestion.</b> Cruising time is not modelled, nor the queue that forms when many cars go to one lot. Adding it would make the cost non-linear and the flow benchmark inexact, which is where the heuristics would be needed."),
      B("<b>Fairness.</b> The optimizer turns away four of six Tech Park drivers because they have no lot nearby and long stays. Cost-minimal is not the same as fair, and a cap on turn-aways per destination would be a sensible constraint."),
      B("<b>Subjective weights.</b> The values 3, 12 and 2 min are assumptions; a different value of time gives a different allocation. A Pareto analysis of walking against fees would show the trade-off instead of hiding it in one number."),
      B("<b>Driver compliance and revenue.</b> The model assumes every driver follows the instruction. It also reduces fee revenue by 27%, which a city would need to weigh."),
      B("<b>Single point of failure.</b> The graph has one articulation point, Central Plaza. The model assumes all roads are open; a closure there would require rerunning the allocation on a changed graph.")]
# ---------------------------------------------------------------- 12
S += [P("12. Conclusion", h1),
      P(f"The project turned a city's parking problem into a weighted undirected graph, used shortest paths and connectivity to compute driving and walking costs, and improved a naive first-come, nearest-lot allocation with local search. "
        f"On the demonstration city, the final allocation costs {ml['total_cost']:.1f} against {mi['total_cost']:.1f}, which is 17.4% lower, shortens the average walk by 24%, and equals the proven optimum from a minimum-cost flow."),
      P("Three lessons stand out. First, graph distances, not map distances, decide what each lot costs a driver. Second, when every lot is full, swaps between two drivers, not single moves, are what improve the allocation. "
        "Third, a heuristic should be checked against an exact benchmark and across demand levels: the sweep showed gaps of up to 0.48% that a single run hid, and showed that annealing is not always better than plain local search. "
        "The fee-revenue drop and the turn-away pattern are reminders that the objective encodes a policy choice.")]
# ---------------------------------------------------------------- refs
refs = ["Shoup, D. C. (2006). Cruising for parking. Transport Policy, 13(6), 479-486. doi:10.1016/j.tranpol.2006.05.005",
        "Kuhn, H. W. (1955). The Hungarian method for the assignment problem. Naval Research Logistics Quarterly, 2(1-2), 83-97. doi:10.1002/nav.3800020109",
        "Ahuja, R. K., Magnanti, T. L., and Orlin, J. B. (1993). Network Flows: Theory, Algorithms, and Applications. Prentice Hall.",
        "West, D. B. (2001). Introduction to Graph Theory, 2nd ed. Prentice Hall.",
        "Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. Numerische Mathematik, 1, 269-271. doi:10.1007/BF01386390",
        "Aarts, E., and Lenstra, J. K. (eds.) (1997). Local Search in Combinatorial Optimization. Wiley.",
        "Kirkpatrick, S., Gelatt, C. D., and Vecchi, M. P. (1983). Optimization by simulated annealing. Science, 220(4598), 671-680. doi:10.1126/science.220.4598.671",
        "Hunter, J. D. (2007). Matplotlib: a 2D graphics environment. Computing in Science and Engineering, 9(3), 90-95.",
        "Virtanen, P., et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods, 17, 261-272. doi:10.1038/s41592-019-2686-2",
        "Cormen, T. H., Leiserson, C. E., Rivest, R. L., and Stein, C. (2022). Introduction to Algorithms, 4th ed. MIT Press."]
S += [P("References", h1)] + [Paragraph(r, ParagraphStyle("r", parent=body, fontSize=9.5, leading=12.5, leftIndent=16, firstLineIndent=-16, alignment=0, spaceAfter=3)) for r in [f"{i+1}. {x}" for i, x in enumerate(refs)]]
S += [P("Reference 1 was checked against its DOI record on 30 November 2026. References 2 to 10 are standard texts and papers cited from memory, so confirm edition and page details before submitting. Reference 10 is a general text on algorithms and is not cited in the body.", ParagraphStyle("n2", parent=body, fontSize=9, textColor=colors.HexColor("#444")))]
# ---------------------------------------------------------------- appendices
S += [PageBreak(), P("Appendix A. Program run log", h1), Preformatted(open("outputs/run_log.txt").read().replace("\u2192", "->"), mono),
      Spacer(1, 4*mm), P("Verification log (verify.py)", h2), Preformatted(open("outputs/verify_log.txt").read(), mono)]
S += [PageBreak(), P("Appendix B. Program listing: parking_allocation.py", h1), Preformatted(open("parking_allocation.py").read(), ParagraphStyle("m2", parent=mono, fontSize=6.6, leading=7.8))]
doc.build(S)
