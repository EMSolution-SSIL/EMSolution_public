"""Synthetic public-page fixtures; no product or private documentation data."""
import hashlib
import json
import time
from emsolution_mcp.http import BASE, Document, DocsUnavailable

HTML = """<!doctype html><html><head><script>not included</script></head><body>
<nav>not included navigation</nav><article class="bd-article">
<section id="overview"><h1>Public input example<a class="headerlink">¶</a></h1>
<p>Keep existing data. H &lt; 0 and A &amp; B are literal.</p>
<section id="values"><h2>Values</h2><div class="highlight-json"><pre>{
  "SMAT_ID": 10,
  "NODE_IDS": [1, 2, 3],
  "POTENTIALS": [0.1, 0.1, 0.1]
}
</pre></div><p>UniqueBodyTerm is part of the published body index.</p></section>
<p>""" + "Long public paragraph. " * 100 + """</p></section></article><footer>not included footer</footer>
</body></html>"""

def catalog():
    entries = []
    for version in ["2026.09", "next"]:
        for language in ["ja", "en"]:
            root = BASE + version + ("/en" if language == "en" else "") + "/"
            for path, title in [("index", "Docs"), ("handbook/inputControl/17_11_POTNODE", "POTNODE example")]:
                entries.append({"id": f"{version}:{language}:{path}", "doc_id": path,
                                "docs_version": version, "language": language, "title": title,
                                "public_url": root + path + ".html", "category": "input",
                                "devices": ["pmsm"], "aliases": ["SMAT_ID", "節点"]})
    return {"latest": "2026.09", "generated_at": "fixture", "entries": entries}

def mapping():
    result = {BASE + "versions.json": json.dumps({"latest": "2026.09", "releases": [
        {"version": version, "languages": ["ja", "en"], "roots": {"ja": version, "en": version + "/en"}}
        for version in ["2026.09", "next"]]})}
    for version in ["2026.09", "next"]:
        for language in ["ja", "en"]:
            root = BASE + version + ("/en" if language == "en" else "") + "/"
            result[root + "searchindex.js"] = "Search.setIndex(" + json.dumps({
                "docnames": ["index", "handbook/inputControl/17_11_POTNODE"],
                "titles": ["Docs", "POTNODE example"], "terms": {"uniquebodyterm": 1},
                "titleterms": {"potnode": 1}}) + ")"
            result[root + "index.html"] = HTML
            result[root + "handbook/inputControl/17_11_POTNODE.html"] = HTML
    return result

class FakeClient:
    def __init__(self, unavailable=()):
        self.values = mapping()
        self.unavailable = set(unavailable)
        self.calls = []
    def get(self, url, *, allow_stale=False):
        self.calls.append(url)
        if url in self.unavailable or url not in self.values:
            raise DocsUnavailable("Fixture unavailable")
        text = self.values[url]
        return Document(url, text, time.time(), hashlib.sha256(text.encode()).hexdigest())
