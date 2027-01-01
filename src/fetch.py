"""Fetch OpenAlex works for each IAM group (inclusion rule in README.md).

Kept: works with an author at the group's home institute whose title or abstract
mentions integrated assessment / IAM, plus works with no abstract in OpenAlex whose
full text names the model. Writes data/works_final.json and data/fetch_report.json.
Optional: OPENALEX_API_KEY (your own key); MAX_REQUESTS caps the number of calls.
"""
import json, os, sys, time, requests
API = "https://api.openalex.org/works"
MAX_REQUESTS = int(os.environ.get("MAX_REQUESTS", "60"))
calls = 0
def get(filt, select="id,title,publication_year,cited_by_count,authorships"):
    global calls
    out, page = [], 1
    while True:
        if calls >= MAX_REQUESTS: sys.exit(f"stopped: MAX_REQUESTS={MAX_REQUESTS} reached")
        params = {"filter": filt, "per-page": 200, "page": page, "select": select}
        if os.environ.get("OPENALEX_API_KEY"): params["api_key"] = os.environ["OPENALEX_API_KEY"]
        r = requests.get(API, params=params, timeout=120); r.raise_for_status(); d = r.json(); calls += 1
        out += d.get("results", [])
        if page * 200 >= (d.get("meta", {}).get("count") or 0): return out
        page += 1; time.sleep(0.3)
def main():
    cfg = json.load(open("config.json")); y = cfg["years"]; final, report = {}, {}
    for g, c in cfg["groups"].items():
        ia = get(f"raw_affiliation_strings.search:{c['affiliation']},title_and_abstract.search:{cfg['integrated_assessment_terms']},publication_year:{y}")
        noab = get(f"raw_affiliation_strings.search:{c['affiliation']},fulltext.search:{c['model_fulltext']},has_abstract:false,publication_year:{y}")
        works = {w["id"]: w for w in ia + noab}; final[g] = list(works.values())
        report[g] = {"integrated_assessment_in_title_or_abstract": len(ia), "no_abstract_fulltext_model_name": len(noab), "kept": len(works)}
        print(g, report[g])
    os.makedirs("data", exist_ok=True)
    json.dump(final, open("data/works_final.json", "w")); json.dump(report, open("data/fetch_report.json", "w"), indent=1)
    print("OpenAlex requests:", calls)
if __name__ == "__main__": main()
