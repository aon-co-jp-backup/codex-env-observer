from urllib.parse import urlparse

LEVELS={"official-docs":"primary","github-repository":"primary-project-source",
        "google-result":"discovery","aruaru-search":"discovery","github-search":"discovery",
        "github-issues":"community-evidence","google-search":"search-entry"}
def finalize_sources(sources):
    unique=[]; seen=set()
    for item in sources:
        url=item.get("url")
        if not isinstance(url,str): unique.append(item); continue
        parsed=urlparse(url)
        if parsed.scheme!="https" or not parsed.netloc:
            item["validation"]="rejected_non_https"; continue
        key=(parsed.netloc.lower(),parsed.path.rstrip("/"),parsed.query)
        if key in seen: continue
        seen.add(key)
        item["evidence_level"]=LEVELS.get(item.get("kind"),"unclassified")
        unique.append(item)
    return unique
