import json, collections, itertools, sys
W = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "data/works_final.json"))
PAT = {"GCAM": ["joint global change research institute", "pacific northwest national lab"],
       "IMAGE": ["pbl netherlands", "planbureau voor de leefomgeving", "netherlands environmental assessment agency"],
       "MESSAGE": ["international institute for applied systems analysis", "iiasa"],
       "REMIND": ["potsdam institute for climate impact research", "potsdam-institut für klimafolgenforschung", "potsdam institut für klimafolgenforschung"],
       "WITCH": ["euro-mediterranean center on climate change", "centro euro-mediterraneo", "european institute on economics and the environment", "fondazione eni enrico mattei", "cmcc"],
       "COFFEE": ["federal university of rio de janeiro", "universidade federal do rio de janeiro", "coppe"],
       "AIM": ["national institute for environmental studies", "kyoto university"]}
ORDER = list(PAT)
papers = {}
for g, ws in W.items():
    for w in ws: papers[w["id"]] = w
def groups_of(a):
    s = " | ".join(a.get("raw_affiliation_strings") or []) + " | " + " | ".join(i.get("display_name") or "" for i in a.get("institutions") or [])
    s = s.lower(); return [g for g, ps in PAT.items() if any(p in s for p in ps)]
cnt = collections.defaultdict(collections.Counter); name = {}
for w in papers.values():
    for a in w["authorships"]:
        au = a["author"]; 
        if not au or not au.get("id"): continue
        name[au["id"]] = au["display_name"]
        for g in set(groups_of(a)): cnt[au["id"]][g] += 1
MIN = 3
member = {}
for aid, c in cnt.items():
    g, n = c.most_common(1)[0]
    if n >= MIN: member[aid] = g
multi = sum(1 for aid in member if sum(1 for g, n in cnt[aid].items() if n >= MIN) > 1)
# edges
E = collections.Counter(); Ebig = collections.Counter(); gp = collections.Counter(); ngroups_paper = []
for w in papers.values():
    ms = sorted({a["author"]["id"] for a in w["authorships"] if a["author"] and a["author"].get("id") in member})
    gs = {member[m] for m in ms}
    for g in gs: gp[g] += 1
    big = len(gs) >= 4
    for x, y in itertools.combinations(ms, 2):
        E[(x, y)] += 1
        if big: Ebig[(x, y)] += 1
cross = collections.Counter(); crossbig = collections.Counter()
for (x, y), n in E.items():
    gx, gy = member[x], member[y]
    if gx != gy:
        k = tuple(sorted((gx, gy), key=ORDER.index)); cross[k] += n; crossbig[k] += Ebig[(x, y)]
# papers with members from >=2 groups, per pair
pp = collections.Counter()
for w in papers.values():
    gs = sorted({member[a["author"]["id"]] for a in w["authorships"] if a["author"] and a["author"].get("id") in member}, key=ORDER.index)
    for k in itertools.combinations(gs, 2): pp[k] += 1
ac = collections.Counter(member.values())
print("members per group:", {g: ac[g] for g in ORDER}, "total", len(member), "| qualify for >1 group:", multi)
print("papers with >=1 member:", {g: gp[g] for g in ORDER}, "| unique papers in corpus:", len(papers))
wi = sum(n for (x, y), n in E.items() if member[x] == member[y]); cr = sum(cross.values()); crb = sum(crossbig.values())
print(f"author-pair links: within {wi}, across {cr}; share of across-links from papers with members of >=4 groups: {crb/cr:.0%}")
print("top cross-group pairs (papers shared / author-pair links / of which from >=4-group papers):")
for k, n in pp.most_common(12): print(f"  {k[0]}-{k[1]}: {n} papers, {cross[k]} links, {crossbig[k]} from >=4-group papers")
json.dump({"member": member, "name": name, "cnt": {a: dict(cnt[a]) for a in member}, "edges": [[x, y, n] for (x, y), n in E.items()],
           "papers": len(papers), "gp": gp, "pp": {f"{a}-{b}": n for (a, b), n in pp.items()}}, open("data/net.json", "w"))
