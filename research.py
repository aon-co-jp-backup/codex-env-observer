"""Evidence-oriented research pack for API/framework conversion."""
import argparse, json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from document_fetch import enrich_official_sources
from google_search import google_results
from source_quality import finalize_sources

OFFICIAL = {
 "rust":["https://doc.rust-lang.org/book/","https://doc.rust-lang.org/reference/"],
 "axum":["https://docs.rs/axum/latest/axum/"],
 "poem":["https://docs.rs/poem/latest/poem/"],
 "cosmo":["https://cosmo-docs.wundergraph.com/","https://wundergraph.com/cosmo/features"],
 "fastapi":["https://fastapi.tiangolo.com/","https://github.com/fastapi/fastapi"],
 "rfastapi":["https://github.com/aon-co-jp/RFastAPI"],
 "rfarea":["https://github.com/aon-co-jp/RFaRea"],
 "rpoem":["https://github.com/aon-co-jp/RPoem"],
 "rporea":["https://github.com/aon-co-jp/RPoRea"],
 "versionless":["https://graphql.org/learn/best-practices/"]
}
def fetch_json(url, headers=None, data=None):
    req=urllib.request.Request(url,data=data,headers={"User-Agent":"OpenEasyDiag/2","Accept":"application/json",**(headers or {})})
    with urllib.request.urlopen(req,timeout=12) as response: return json.loads(response.read(2_000_000))
def research(query, limit=8, aruaru_url=None):
    collected=datetime.now(timezone.utc).isoformat()
    q=urllib.parse.quote(query)
    sources=[{"kind":"google-search","url":"https://www.google.com/search?q="+q,"retrieved_at":collected},
             {"kind":"github-search","url":"https://github.com/search?q="+q+"&type=repositories","retrieved_at":collected}]
    try:
        for item in google_results(query,limit): sources.append({"kind":"google-result",**item,"retrieved_at":collected})
    except Exception as exc: sources.append({"kind":"google-search","status":"unavailable","error":type(exc).__name__,"retrieved_at":collected})
    terms=set(re.findall(r"[a-zA-Z][a-zA-Z0-9_-]*",query.lower()))
    for key,urls in OFFICIAL.items():
        if key in terms:
            sources.extend({"kind":"official-docs","url":u,"retrieved_at":collected} for u in urls)
    try:
        data=fetch_json("https://api.github.com/search/repositories?q="+q+"&per_page="+str(max(1,min(limit,20))),
                        {"Accept":"application/vnd.github+json"})
        for item in data.get("items",[]):
            sources.append({"kind":"github-repository","title":item.get("full_name"),"description":item.get("description"),
              "url":item.get("html_url"),"stars":item.get("stargazers_count"),"retrieved_at":collected})
    except Exception as e: sources.append({"kind":"github-api","error":type(e).__name__,"retrieved_at":collected})
    base=aruaru_url or os.getenv("ARUARU_LLM_SEARCH_URL","http://127.0.0.1:4610")
    if base:
        try:
            body=json.dumps({"q":query,"n":max(1,min(limit,20)),"hl":"en","gl":"us"}).encode()
            data=fetch_json(base.rstrip("/")+"/aruaru_search.Search/Search",data=body)
            for item in data.get("results",[]):
                if isinstance(item,dict) and (item.get("url") or item.get("link")):
                    sources.append({"kind":"aruaru-search","title":item.get("title",""),"snippet":item.get("snippet",""),
                                    "url":item.get("url") or item.get("link"),"retrieved_at":collected})
        except Exception as e: sources.append({"kind":"aruaru-search","status":"unavailable","error":type(e).__name__,"http_status":getattr(e,"code",None),"retrieved_at":collected})
    enrich_official_sources(sources)
    sources=finalize_sources(sources)
    failures=sum(1 for x in sources if x.get("status")=="unavailable" or x.get("fetch_status")=="unavailable")
    return {"schema":"open-easy-diag-research/2","query":query,"collected_at":collected,
            "review_required":True,"source_count":len(sources),"failed_sources":failures,"sources":sources}
def main():
    p=argparse.ArgumentParser(); p.add_argument("query"); p.add_argument("--limit",type=int,default=8)
    p.add_argument("--aruaru-url"); p.add_argument("--out",type=Path)
    if hasattr(sys.stdout,"reconfigure"): sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
    a=p.parse_args(); pack=research(a.query,a.limit,a.aruaru_url); text=json.dumps(pack,ensure_ascii=False,indent=2)
    if a.out: a.out.write_text(text+"\n",encoding="utf-8")
    print(text)
if __name__=="__main__": main()
