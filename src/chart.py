import json, math, collections, os
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Wedge
D = json.load(open("data/net.json")); member = D["member"]; name = D["name"]; cnt = D["cnt"]
ORDER = ["GCAM", "IMAGE", "MESSAGE", "REMIND", "WITCH", "COFFEE", "AIM"]
COL = {"GCAM": "#56B4E9", "IMAGE": "#009E73", "MESSAGE": "#E69F00", "REMIND": "#CC79A7", "WITCH": "#F0E442", "COFFEE": "#D55E00", "AIM": "#8C9EFF"}
# TOTAL = authors shown around the circle (env IAM_TOTAL, default below), shared out in proportion to each
# group's member count; within a group the authors with most papers at the home institute are shown.
TOTAL = int(os.environ.get("IAM_TOTAL", "240"))
deg = collections.Counter()
for x, y, n in D["edges"]: deg[x] += n; deg[y] += n
mem = {g: sorted([a for a, gg in member.items() if gg == g], key=lambda a: (-cnt[a][g], -deg[a])) for g in ORDER}
TOTAL = min(TOTAL, len(member)); quota = {g: TOTAL*len(mem[g])/len(member) for g in ORDER}
take = {g: int(quota[g]) for g in ORDER}
for g in sorted(ORDER, key=lambda g: -(quota[g] - take[g]))[:TOTAL - sum(take.values())]: take[g] += 1
sel = {g: sorted(mem[g][:take[g]], key=lambda a: name[a].split()[-1].lower()) for g in ORDER}
shown = {a for g in ORDER for a in sel[g]}
gap = 0.06; tot = sum(len(sel[g]) for g in ORDER); span = 2*math.pi - gap*len(ORDER)
FS = round(min(24, 0.85*1075*span/tot), 1)  # label size in page units (1000 = circle radius)
pos, ang, a0 = {}, {}, math.pi/2
arcs = {}
for g in ORDER:
    n = len(sel[g]); w = span*n/tot; st = a0
    for i, a in enumerate(sel[g]):
        t = st - w*(i+0.5)/n; ang[a] = t; pos[a] = np.array([math.cos(t), math.sin(t)])
    arcs[g] = (st - w, st); a0 = st - w - gap
fig = plt.figure(figsize=(180/25.4, 170/25.4), facecolor="#0b0c10"); ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor("#0b0c10")
ax.set_xlim(-1.75, 1.75); ax.set_ylim(-1.65, 1.65); ax.set_aspect("equal"); ax.axis("off")
E = [(x, y, n) for x, y, n in D["edges"] if x in shown and y in shown and n >= 2]
wmax = max(n for _, _, n in E)
def curve(p, q, pull):
    c = (p + q)/2*pull
    return Path([p*0.97, c, q*0.97], [Path.MOVETO, Path.CURVE3, Path.CURVE3])
for x, y, n in sorted(E, key=lambda e: e[2]):
    same = member[x] == member[y]
    if same:
        ax.add_patch(PathPatch(curve(pos[x], pos[y], 0.75), fc="none", ec=COL[member[x]], lw=0.2+0.9*n/wmax, alpha=0.25+0.5*n/wmax, zorder=1))
    else:
        ax.add_patch(PathPatch(curve(pos[x], pos[y], 0.05), fc="none", ec="#a9c4e8", lw=0.15+1.2*n/wmax, alpha=0.18+0.55*n/wmax, zorder=2))
for g in ORDER:
    s, e = arcs[g]
    ax.add_patch(Wedge((0, 0), 1.0, math.degrees(s), math.degrees(e), width=0.025, fc=COL[g], ec="none", zorder=3))
PART = {"van", "von", "der", "den", "de", "da", "di", "del", "dos", "das", "le", "la"}
def short(full):
    """First initial, then surname (with particles such as van, de): 'J. Edmonds', 'H. van Soest'."""
    p = full.replace(",", " ").split()
    if len(p) < 2: return full
    i = len(p) - 1
    while i > 1 and p[i-1].lower() in PART: i -= 1
    return f"{p[0][0]}. {' '.join(p[i:])}"
for a in shown:
    g = member[a]; t = ang[a]; p = pos[a]*1.04
    ax.scatter(*p, s=3+9*min(cnt[a][g], 40)/40, c=COL[g], zorder=4, linewidths=0)
    d = math.degrees(t) % 360; left = 90 < d < 270  # left half turned 180 degrees so no name is upside down
    ax.text(*(pos[a]*1.075), short(name[a]), rotation=d+180 if left else d, rotation_mode="anchor", ha="right" if left else "left", va="center", fontsize=3.6*FS/24, color="#c8c8c8", zorder=5)
for i, g in enumerate(ORDER):
    y = 1.58 - i*0.085
    ax.text(1.66, y, g, ha="right", va="center", fontsize=7, color=COL[g], fontweight="bold")
    ax.scatter(1.71, y, s=14, c=COL[g], linewidths=0)
ax.text(1.66, 1.58 - 7*0.085, "across groups", ha="right", va="center", fontsize=6, color="#a9c4e8")
ax.plot([1.685, 1.735], [1.58 - 7*0.085]*2, color="#a9c4e8", lw=1.2)
stats = [(f"{D['papers']:,}", "papers analysed"), ("2016–2026", "time frame"), (f"{len(member)}", "authors in 7 groups")]
for i, (big, cap) in enumerate(stats):
    y = -1.18 - i*0.17
    ax.text(1.72, y, big, ha="right", va="bottom", fontsize=13, color="white", fontweight="bold")
    ax.text(1.72, y-0.005, cap, ha="right", va="top", fontsize=5.5, color="#9a9a9a")
ax.text(-1.72, -1.6, f"Source: OpenAlex. Dots: {tot} of {len(member)} authors, shared by group size; in each group those with most papers at the home institute. Links with ≥2 shared papers.", fontsize=4.2, color="#8a8a8a", ha="left")
os.makedirs("output", exist_ok=True); fig.savefig("output/iam_coauthorship.pdf", facecolor=fig.get_facecolor()); fig.savefig("output/iam_coauthorship.png", dpi=400, facecolor=fig.get_facecolor())
# interactive page: same layout, drawn as SVG in the browser
web = {"nodes": [{"id": a, "x": round(float(pos[a][0]), 4), "y": round(float(pos[a][1]), 4), "deg": round(math.degrees(ang[a]) % 360, 2),
                  "label": short(name[a]), "name": name[a], "group": member[a], "papers": cnt[a][member[a]]} for g in ORDER for a in sel[g]],
       "edges": [[x, y, n] for x, y, n in D["edges"] if x in shown and y in shown],
       "groups": [{"g": g, "col": COL[g], "s": round(math.degrees(arcs[g][0]), 2), "e": round(math.degrees(arcs[g][1]), 2)} for g in ORDER],
       "papers": D["papers"], "authors": len(member), "shown": tot, "fs": FS, "per": {g: len(sel[g]) for g in ORDER}}
# paper and co-author lists for the panel under the chart: every paper with a member (all members can be looked up)
alias = D.get("alias", {})
works = {}
for ws in json.load(open("data/works_final.json")).values():
    for w in ws: works[w["id"]] = w
CIT = json.load(open("data/cites.json")) if os.path.exists("data/cites.json") else {}
A, aix, P = [], {}, []
for w in sorted(works.values(), key=lambda w: (-(w.get("publication_year") or 0), w.get("title") or "")):
    ids = [alias.get(i, i) for i in ((x.get("author") or {}).get("id") for x in w["authorships"])]
    if not set(member).intersection(ids): continue
    row = []
    for x in w["authorships"]:
        au = x.get("author") or {}; i = alias.get(au.get("id"), au.get("id"))
        if not i or (aix.get(i) is not None and aix[i] in row): continue
        if i not in aix: aix[i] = len(A); A.append([name.get(i) or au.get("display_name") or "", member.get(i, "")])
        row.append(aix[i])
    P.append([w.get("title") or "", w.get("publication_year"), w["id"].rsplit("/", 1)[-1], row, CIT.get(w["id"], w.get("cited_by_count"))])
for n in web["nodes"]: n["ai"] = aix.get(n["id"])
# IAM-index: an h-index over the papers of the whole IAM field (data/field.json, built by the field fetch:
# {"n_authors": N, "h": {author_id: h}}). Top n% = share of all N field authors with an index at least as high
# (ties count against the person), rounded up: one decimal below 10%. Left out until the whole field is in.
if os.path.exists("data/field.json"):
    F = json.load(open("data/field.json")); fh = F["h"]; Hs = sorted(fh.values()); NA = F["n_authors"]
    import bisect
    def top(h):
        share = 100*(len(Hs) - bisect.bisect_left(Hs, h))/NA  # authors absent from fh have index 0
        return math.ceil(share*10)/10 if share < 10 else math.ceil(share)
    web["IX"] = {"pool": NA, "field": F.get("definition", ""), "rank": {aix[a]: [fh.get(a, 0), top(fh.get(a, 0))] for a in member if a in aix}}
web["M"] = sorted([[name[a], g, cnt[a][g], aix.get(a), a in shown] for a, g in member.items()], key=lambda m: m[0])
web["A"], web["P"], web["years"] = A, P, json.load(open("config.json"))["years"].replace("-", "–")
html = open(os.path.join(os.path.dirname(__file__), "page.html")).read().replace("/*DATA*/null", json.dumps(web, ensure_ascii=False).replace("</", "<\\/"))
open("output/iam_coauthorship.html", "w").write(html)
print("shown", len(shown), "edges drawn", len(E), "cross drawn", sum(1 for x,y,n in E if member[x]!=member[y]))
