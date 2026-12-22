"""Best-effort Google HTML result extraction. No cookies or credentials."""
from html.parser import HTMLParser
import re
import urllib.parse
import urllib.request

class Results(HTMLParser):
    def __init__(self):
        super().__init__(); self.items=[]; self.link=None; self.title=[]; self.snippet=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=="a" and attrs.get("href","").startswith("http") and "google." not in attrs["href"]:
            self.link=attrs["href"]; self.title=[]; self.snippet=[]
        elif self.link and tag in ("h3","div","span") and attrs.get("class"):
            if tag=="h3": self.capture_title=True
    def handle_data(self,data):
        if self.link: self.title.append(data)
    def handle_endtag(self,tag):
        if tag=="a" and self.link:
            title=" ".join(" ".join(self.title).split())
            if title and self.link.startswith("https://"):
                self.items.append({"title":title,"url":self.link})
            self.link=None

def google_results(query,limit=8):
    url="https://www.google.com/search?q="+urllib.parse.quote(query)+"&num="+str(max(1,min(limit,20)))
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 OpenEasyDiag/2","Accept":"text/html"})
    with urllib.request.urlopen(req,timeout=10) as response: html=response.read(1_000_000).decode("utf-8","replace")
    parser=Results(); parser.feed(html)
    unique=[]; seen=set()
    for item in parser.items:
        if item["url"] not in seen: seen.add(item["url"]); unique.append(item)
        if len(unique)>=limit: break
    if not unique: raise ValueError("Google returned no parseable results")
    return unique
