"""Verify candidate references against Crossref (bibliographic record) and PubMed (abstract).
Usage: python3 verify.py <doi> [<doi> ...]   -> prints metadata + abstract for each DOI
Only uses the standard library."""
import sys, json, urllib.request, urllib.parse, re, html, time
UA = {"User-Agent": "Mozilla/5.0 (reference-verifier; mailto:verify@example.org)"}
def get(url, timeout=25, tries=4):
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            last = e
            if getattr(e, "code", None) == 404: raise
            time.sleep(1.5 * (k + 1))
    raise last
def crossref(doi):
    try:
        m = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")))["message"]
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}
    au = m.get("author", [])
    names = [f"{a.get('family','')} {''.join(p[0] for p in a.get('given','').replace('-',' ').split())}".strip() for a in au]
    dp = (m.get("published-print") or m.get("published") or m.get("issued") or {}).get("date-parts", [[None]])[0]
    return {"title": html.unescape(re.sub(r"<[^>]+>", "", (m.get("title") or [""])[0])),
            "journal": (m.get("container-title") or [""])[0], "year": dp[0],
            "volume": m.get("volume"), "issue": m.get("issue"), "pages": m.get("page") or m.get("article-number"),
            "n_authors": len(names), "authors": names[:6], "type": m.get("type"), "publisher": m.get("publisher")}
def pubmed(doi):
    try:
        s = json.loads(get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term=" + urllib.parse.quote(f'"{doi}"[AID]')))
        ids = s["esearchresult"]["idlist"]
        if not ids: return {"pmid": None}
        pmid = ids[0]
        time.sleep(0.4)
        x = get(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={pmid}&rettype=abstract&retmode=xml")
        ab = " ".join(html.unescape(re.sub(r"<[^>]+>", "", a)) for a in re.findall(r"<AbstractText[^>]*>(.*?)</AbstractText>", x, flags=re.S))
        ti = re.search(r"<ArticleTitle>(.*?)</ArticleTitle>", x, flags=re.S)
        pmc = re.search(r'<ArticleId IdType="pmc">(PMC\d+)</ArticleId>', x)
        return {"pmid": pmid, "pmc": pmc.group(1) if pmc else None,
                "pm_title": html.unescape(re.sub(r"<[^>]+>", "", ti.group(1))) if ti else None, "abstract": ab}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}
if __name__ == "__main__":
    for doi in sys.argv[1:]:
        c = crossref(doi); time.sleep(0.3); p = pubmed(doi); time.sleep(0.4)
        print("=" * 110); print("DOI     :", doi)
        if "error" in c: print("CROSSREF ERROR:", c["error"])
        else:
            print("TITLE   :", c["title"]); print("AUTHORS :", ", ".join(c["authors"]), f"(n={c['n_authors']})")
            print(f"SOURCE  : {c['journal']} {c['year']};{c['volume']}({c['issue']}):{c['pages']}  [{c['type']}; {c['publisher']}]")
        print("PUBMED  :", {k: v for k, v in p.items() if k != "abstract"})
        if p.get("abstract"): print("ABSTRACT:", p["abstract"])
