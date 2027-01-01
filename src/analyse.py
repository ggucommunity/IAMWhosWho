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
import re, unicodedata
def groups_of(a):
    s = " | ".join(a.get("raw_affiliation_strings") or []) + " | " + " | ".join(i.get("display_name") or "" for i in a.get("institutions") or [])
    s = s.lower(); return [g for g, ps in PAT.items() if any(p in s for p in ps)]
# Clean-up settled by the data itself:
# 1. one person split into two OpenAlex records: same full name, same home institute and a shared co-author -> one record
# 2. a name OpenAlex shows in a non-Latin script gets the Latin form most often printed on the papers
def key(n): return " ".join(re.sub(r"[^a-z ]", " ", unicodedata.normalize("NFKD", n or "").encode("ascii", "ignore").decode().lower()).split())
seen, rawn = collections.defaultdict(lambda: [collections.Counter(), set()]), collections.defaultdict(collections.Counter)
for w in papers.values():
    for a in w["authorships"]:
        au = a["author"] or {}
        if not au.get("id"): continue
        seen[au["id"]][0][au.get("display_name")] += 1; seen[au["id"]][1].update(groups_of(a)); rawn[au["id"]][a.get("raw_author_name")] += 1
co = collections.defaultdict(set)
for w in papers.values():
    ids = {(a["author"] or {}).get("id") for a in w["authorships"]} - {None}
    for i in ids: co[i] |= ids - {i}
byname = collections.defaultdict(list)
for i, (c, gs) in seen.items():
    if gs: byname[key(c.most_common(1)[0][0])].append(i)
alias = {}
for ids in byname.values():
    ids.sort(key=lambda i: -sum(seen[i][0].values()))
    for i in ids[1:]:
        if seen[i][1] & seen[ids[0]][1] and co[i] & co[ids[0]]: alias[i] = ids[0]
for w in papers.values():
    for a in w["authorships"]:
        if a["author"] and a["author"].get("id") in alias: a["author"] = dict(a["author"], id=alias[a["author"]["id"]])
latin = {}
for i, c in rawn.items():
    dn = seen[i][0].most_common(1)[0][0] or ""
    if re.search(r"[^\u0000-\u024f\s.'’‐-]", dn):
        r = next((x for x, _ in c.most_common() if x and not re.search(r"[^\u0000-\u024f\s.,'’‐-]", x)), None)
        if r: latin[i] = " ".join(reversed(r.split(", ", 1))) if ", " in r else r
cnt = collections.defaultdict(collections.Counter); name = {}
for w in papers.values():
    for a in w["authorships"]:
        au = a["author"]; 
        if not au or not au.get("id"): continue
        name[au["id"]] = latin.get(au["id"], au["display_name"])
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
print("merged split records:", {k.rsplit("/", 1)[1]: v.rsplit("/", 1)[1] for k, v in alias.items()}, "| Latin names:", list(latin.values()))
print("members per group:", {g: ac[g] for g in ORDER}, "total", len(member), "| qualify for >1 group:", multi)
print("papers with >=1 member:", {g: gp[g] for g in ORDER}, "| unique papers in corpus:", len(papers))
wi = sum(n for (x, y), n in E.items() if member[x] == member[y]); cr = sum(cross.values()); crb = sum(crossbig.values())
print(f"author-pair links: within {wi}, across {cr}; share of across-links from papers with members of >=4 groups: {crb/cr:.0%}")
print("top cross-group pairs (papers shared / author-pair links / of which from >=4-group papers):")
for k, n in pp.most_common(12): print(f"  {k[0]}-{k[1]}: {n} papers, {cross[k]} links, {crossbig[k]} from >=4-group papers")
json.dump({"member": member, "name": name, "cnt": {a: dict(cnt[a]) for a in member}, "edges": [[x, y, n] for (x, y), n in E.items()],
           "papers": len(papers), "gp": gp, "alias": alias, "pp": {f"{a}-{b}": n for (a, b), n in pp.items()}}, open("data/net.json", "w"))
