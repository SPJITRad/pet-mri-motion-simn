"""Rebuild verified.json (Crossref/PubMed records incl. abstracts) and pubmed_summary.json (NLM citation data)."""
import re, glob, json, time, urllib.request
recs = {}
for f in sorted(glob.glob('batch*.txt')):
    for b in open(f).read().split("=" * 110):
        m = re.search(r"^DOI\s*:\s*(\S+)", b, flags=re.M)
        if m: recs[m.group(1).lower()] = b
idx = {}
for doi, b in recs.items():
    g = lambda k: (re.search(rf"^{k}\s*:\s*(.*)$", b, flags=re.M) or [None, ""])[1].strip()
    pm = re.search(r"'pmid': '(\d+)'", g("PUBMED")); pmc = re.search(r"'pmc': '(PMC\d+)'", g("PUBMED"))
    idx[doi] = {"title": g("TITLE"), "authors": g("AUTHORS"), "source": g("SOURCE"),
                "pmid": pm.group(1) if pm else None, "pmc": pmc.group(1) if pmc else None,
                "abstract": b.split("ABSTRACT:")[1].strip() if "ABSTRACT:" in b else ""}
json.dump(idx, open("verified.json", "w"), indent=1, ensure_ascii=False)
pmids = [v["pmid"] for v in idx.values() if v["pmid"]]
url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(pmids)
for attempt in range(5):
    try:
        res = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ref-check/1.0"}), timeout=40))["result"]; break
    except Exception as e:
        print("retry", attempt, e); time.sleep(3 + 2 * attempt)
json.dump(res, open("pubmed_summary.json", "w"), indent=1, ensure_ascii=False)
print(f"verified.json: {len(idx)} records | PubMed summaries: {len(res) - 1} | no PMID: {[d for d, v in idx.items() if not v['pmid']]}")
bad = 0
for doi, v in sorted(idx.items(), key=lambda kv: kv[1]["source"][-90:]):
    if not v["pmid"]:
        print(f"-- {doi} | (Crossref only) {v['authors']} | {v['title'][:70]} | {v['source'][:70]}"); continue
    s = res[v["pmid"]]
    pdoi = next((a["value"].lower() for a in s["articleids"] if a["idtype"] == "doi"), None)
    ok = "OK " if pdoi == doi else "!! "; bad += pdoi != doi
    au = [a["name"] for a in s["authors"]]
    print(f"{ok}{doi} | {v['pmid']} | {', '.join(au[:3])}{' +' + str(len(au) - 3) if len(au) > 3 else ''} | {s['source']}. {s['pubdate']};{s['volume']}({s['issue']}):{s['pages']} | {s['title'][:62]}")
print("DOI mismatches between Crossref and PubMed:", bad)
