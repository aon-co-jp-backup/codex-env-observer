import html
import re
import urllib.request

def fetch_document(url, timeout=8, max_bytes=500_000):
    request=urllib.request.Request(url,headers={"User-Agent":"OpenEasyDiag/2","Accept":"text/html"})
    with urllib.request.urlopen(request,timeout=timeout) as response:
        raw=response.read(max_bytes).decode("utf-8","replace")
    title=re.search(r"<title[^>]*>(.*?)</title>",raw,re.I|re.S)
    clean=re.sub(r"<script\b.*?</script>|<style\b.*?</style>"," ",raw,flags=re.I|re.S)
    text=html.unescape(re.sub(r"<[^>]+>"," ",clean))
    text=re.sub(r"\s+"," ",text).strip()
    return {"title":html.unescape(title.group(1)).strip() if title else "",
            "excerpt":text[:700],"content_truncated":len(raw)>=max_bytes}

def enrich_official_sources(sources):
    for item in sources:
        if item.get("kind")!="official-docs": continue
        try: item.update(fetch_document(item["url"]))
        except Exception as exc:
            item["fetch_status"]="unavailable"
            item["fetch_error"]=type(exc).__name__
        else: item["fetch_status"]="fetched"
    return sources
