import json, collections, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from parking_allocation import *
I = Instance(DEMO); R = run_all(I); nm = DEMO["locations"]
pos = {0:(5,9.2),1:(-0.5,6.3),2:(5,0),3:(5,5.2),4:(7,6.8),5:(3.6,7.3),6:(7,4.0),7:(9.6,5.4),8:(0.8,3.2),9:(9.4,1.9),10:(2.5,4.4),11:(1.6,8.7),12:(7,1.5),13:(7.4,-0.4)}
C = {"gate":"#e07b00","dest":"#1f6f8b","lot":"#2e7d32","plain":"#9aa5ad"}
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9})
# Fig 1 network
fig, ax = plt.subplots(figsize=(9,6.2))
for u,v,w in I.G.edges:
    (x1,y1),(x2,y2)=pos[u],pos[v]; ax.plot([x1,x2],[y1,y2],color="#b5bcc2",lw=1.6,zorder=1)
    ax.text((x1+x2)/2,(y1+y2)/2,f"{w}",fontsize=7.5,color="#444",ha="center",va="center",
            bbox=dict(fc="white",ec="none",pad=0.6),zorder=2)
dest={d["node"]:d["drivers"] for d in DEMO["destinations"]}; lotn={l["node"]:(k,l) for k,l in enumerate(DEMO["lots"])}
for v,(x,y) in pos.items():
    if v in DEMO["gates"]: ax.scatter(x,y,s=260,marker="^",c=C["gate"],zorder=3,ec="k")
    elif v in dest: ax.scatter(x,y,s=300,marker="o",c=C["dest"],zorder=3,ec="k")
    else: ax.scatter(x,y,s=120,marker="o",c=C["plain"],zorder=3,ec="k")
    lab=nm[v]+(f"\n({dest[v]} drivers)" if v in dest else "")
    ax.text(x,y+0.42,lab,ha="center",va="bottom",fontsize=8,fontweight="bold")
for v,(k,l) in lotn.items():
    x,y=pos[v]; ax.scatter(x+0.0,y-0.0,s=90,marker="s",c=C["lot"],zorder=4,ec="k")
    dx,dy,ha,va=({4:(0.3,0.0,'left','center'),7:(0,-0.38,'center','top'),9:(0,-0.38,'center','top'),12:(-0.3,0,'right','center'),6:(0.3,-0.1,'left','top'),3:(0,-0.38,'center','top'),8:(0,-0.38,'center','top')}[v])
    ax.text(x+dx,y+dy,f"P{k+1} {l['name']}\ncap {l['capacity']}, EUR {l['price']:.0f}/h",ha=ha,va=va,fontsize=7,color=C["lot"])
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([],[],marker="^",ls="",c=C["gate"],mec="k",ms=10,label="City entry gate"),
  Line2D([],[],marker="o",ls="",c=C["dest"],mec="k",ms=10,label="Destination with drivers"),
  Line2D([],[],marker="o",ls="",c=C["plain"],mec="k",ms=8,label="Junction"),
  Line2D([],[],marker="s",ls="",c=C["lot"],mec="k",ms=8,label="Parking lot (P)")],loc="lower left",fontsize=8,frameon=True)
ax.set_xlim(-1.5,11.5); ax.set_ylim(-1.2,10.4); ax.axis("off"); plt.tight_layout(); plt.savefig("outputs/fig1_network.png",dpi=200); plt.close()
# Fig 2 per-destination cost
fig, ax = plt.subplots(figsize=(8,3.8)); names=[]; ci=[]; cl=[]
for d in DEMO["destinations"]:
    ids=[i for i in range(I.N) if I.drivers[i][1]==d["node"]]
    names.append(nm[d["node"]]); ci.append(sum(I.cost[i][R["initial"]["a"][i]] for i in ids)/len(ids)); cl.append(sum(I.cost[i][R["local"]["a"][i]] for i in ids)/len(ids))
import numpy as np; x=np.arange(len(names)); ax.bar(x-0.2,ci,0.4,label="Initial (FCFS nearest)",color="#9aa5ad"); ax.bar(x+0.2,cl,0.4,label="Local search",color="#1f6f8b")
ax.set_xticks(x); ax.set_xticklabels(names,rotation=20,ha="right"); ax.set_ylabel("Average cost per driver (min-equivalent)"); ax.legend(frameon=False)
ax.spines[["top","right"]].set_visible(False); plt.tight_layout(); plt.savefig("outputs/fig2_destination_cost.png",dpi=200); plt.close()
# Fig 3 sweep
rows=list(csv.DictReader(open("outputs/demand_sweep.csv"))); n=[int(r["drivers"]) for r in rows]
f=lambda k:[float(r[k]) for r in rows]
fig,(a1,a2)=plt.subplots(1,2,figsize=(9,3.6))
a1.plot(n,f("initial"),"o-",c="#9aa5ad",label="Initial"); a1.plot(n,f("local"),"s-",c="#1f6f8b",label="Local search"); a1.plot(n,f("sa_mean"),"^--",c="#e07b00",label="Simulated annealing (mean of 5)"); a1.plot(n,f("optimum"),"k:",label="Optimum (flow)")
a1.set_xlabel("Number of drivers"); a1.set_ylabel("Total cost"); a1.legend(frameon=False,fontsize=7.5); a1.spines[["top","right"]].set_visible(False)
gap=[100*(l-o)/o for l,o in zip(f("local"),f("optimum"))]; gs=[100*(l-o)/o for l,o in zip(f("sa_mean"),f("optimum"))]
a2.bar(np.arange(len(n))-0.2,gap,0.4,color="#1f6f8b",label="Local search"); a2.bar(np.arange(len(n))+0.2,gs,0.4,color="#e07b00",label="Simulated annealing")
a2.set_xticks(range(len(n))); a2.set_xticklabels(n); a2.set_xlabel("Number of drivers"); a2.set_ylabel("Gap above optimum (%)"); a2.legend(frameon=False,fontsize=7.5); a2.spines[["top","right"]].set_visible(False)
plt.tight_layout(); plt.savefig("outputs/fig3_sweep.png",dpi=200); plt.close()
# Fig 4 convergence
fig,ax=plt.subplots(figsize=(7.5,3.4)); tr=R["local"]["info"]["trace"]; ax.plot(range(len(tr)),tr,"o-",ms=3,c="#1f6f8b",label="Local search (per iteration)")
ax2=ax.twiny(); st=R["sa"]["info"]["trace"]; ax2.plot(range(len(st)),st,c="#e07b00",label="Simulated annealing best (per 500 steps)")
ax.axhline(I.total(R["opt"]["a"]),c="k",ls=":",label="Optimum"); ax.set_xlabel("Local-search iteration"); ax2.set_xlabel("Annealing checkpoint")
ax.set_ylabel("Total cost"); h1,l1=ax.get_legend_handles_labels(); h2,l2=ax2.get_legend_handles_labels(); ax.legend(h1+h2,l1+l2,frameon=False,fontsize=8)
ax.spines[["top"]].set_visible(False); ax2.spines[["top"]].set_visible(False); plt.tight_layout(); plt.savefig("outputs/fig4_convergence.png",dpi=200); plt.close()
sa=R["sa_all"]; print("SA runs",sa,sum(sa)/len(sa), sum(1 for s in sa if s<2228.7))
