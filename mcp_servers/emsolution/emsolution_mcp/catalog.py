"""Shared metadata search used by the public CLI and the MCP service."""
import json
from pathlib import PurePosixPath
import unicodedata

def normalized(value):
    return unicodedata.normalize("NFKC", str(value)).casefold()


def parse_sphinx(text):
    text = text.strip()
    prefix = "Search.setIndex("
    if not text.startswith(prefix):
        raise ValueError("Not a Sphinx search index")
    body = text[len(prefix):].rstrip(";").rstrip()
    if not body.endswith(")"):
        raise ValueError("Incomplete Sphinx search index")
    result = json.loads(body[:-1])
    if not isinstance(result, dict) or len(result["docnames"]) != len(result["titles"]):
        raise ValueError("Invalid search index document list")
    return result


def page_path(value):
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or "\\" in value or "://" in value:
        raise ValueError("Unsafe public document path")
    return path.as_posix()


def select_version(catalog, version):
    version = catalog["latest"] if version == "latest" else version
    if version not in {e["docs_version"] for e in catalog["entries"]}:
        raise ValueError("Unknown Docs version: " + version)
    return version


def search(catalog, query="", *, version="latest", language="ja", category=None, device=None, limit=10):
    version = select_version(catalog, version)
    if language not in {"ja", "en"} or limit < 1:
        raise ValueError("Use language ja/en and positive limit")
    tokens = normalized(query).split()
    ranked = []
    for entry in catalog["entries"]:
        if entry["docs_version"] != version or entry["language"] != language:
            continue
        if category and entry["category"] != category:
            continue
        if device and device not in entry["devices"]:
            continue
        title = normalized(entry["title"])
        haystack = normalized(" ".join([entry["title"], entry["doc_id"], entry["category"],
                                       *entry["aliases"], *entry["devices"]]))
        if not all(token in haystack for token in tokens):
            continue
        score = sum(5 if token in title else 1 for token in tokens)
        ranked.append((-score, entry["doc_id"], entry))
    return [item[2] for item in sorted(ranked, key=lambda item: (item[0], item[1]))[:limit]]


def term_matches(index, query):
    """Use Sphinx terms as data; do not evaluate its JavaScript wrapper."""
    tokens = normalized(query).split()
    if not tokens:
        return set()
    found = []
    for token in tokens:
        positions = set()
        for mapping in (index.get("terms", {}), index.get("titleterms", {})):
            for term, value in mapping.items():
                if normalized(term) != token:
                    continue
                values = value if isinstance(value, list) else [value]
                positions.update(i for i in values if isinstance(i, int) and not isinstance(i, bool))
        found.append(positions)
    positions = set.intersection(*found) if found else set()
    names = index["docnames"]
    return {names[i] for i in positions if 0 <= i < len(names)}
