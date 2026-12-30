"""Versioned search and retrieval of already-published EMSolution Docs."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.parse
from .catalog import normalized, parse_sphinx, search, select_version, term_matches
from .html import extract
from .http import BASE, DocsUnavailable, PublicClient, check_public_url

DATA = Path(__file__).resolve().parent / "data/catalog.json"

def source_info(document):
    return {"public_url": document.url,
            "retrieved_at": datetime.fromtimestamp(document.fetched_at, timezone.utc).isoformat(),
            "page_sha256": document.sha256, "cache_status": document.cache_status}

class DocsService:
    def __init__(self, *, catalog_path=None, catalog=None, client=None):
        self.catalog = catalog if catalog is not None else json.loads(Path(catalog_path or DATA).read_text(encoding="utf-8"))
        self.client = client or PublicClient()
        self.entries = self.catalog["entries"]
        self.by_key = {}
        for entry in self.entries:
            check_public_url(entry["public_url"])
            key = (entry["docs_version"], entry["language"], entry["doc_id"])
            if key in self.by_key:
                raise ValueError("Duplicate catalog identity")
            self.by_key[key] = entry

    def list_docs_versions(self):
        known = {(e["docs_version"], e["language"]) for e in self.entries}
        try:
            document = self.client.get(BASE + "versions.json")
            value = json.loads(document.text)
            releases = []
            for release in value["releases"]:
                releases.append({
                    "version": release["version"], "languages": release["languages"],
                    "catalog_languages": sorted(lang for version, lang in known if version == release["version"]),
                    "roots": release["roots"]})
            if value["latest"] not in {x["version"] for x in releases}:
                raise ValueError("Published latest version has no release entry")
            return {"latest": value["latest"], "releases": releases, "source": source_info(document),
                    "catalog_generated_at": self.catalog.get("generated_at"),
                    "note": "Next requires explicit selection. Refresh the catalog before using an unindexed new release."}
        except (DocsUnavailable, ValueError, KeyError, TypeError) as exc:
            versions = sorted({v for v, _ in known})
            return {"latest": self.catalog["latest"],
                    "releases": [{"version": v, "languages": sorted(lang for version, lang in known if version == v),
                                  "catalog_languages": sorted(lang for version, lang in known if version == v)} for v in versions],
                    "source": {"kind": "bundled-catalog", "live_metadata_unavailable": str(exc)},
                    "catalog_generated_at": self.catalog.get("generated_at"),
                    "note": "Live version metadata unavailable; no claim that this snapshot is current."}

    def _version(self, value):
        if value == "latest":
            metadata = self.list_docs_versions()
            if metadata["source"].get("kind") == "bundled-catalog":
                raise DocsUnavailable("Cannot resolve live latest; choose an explicit version from list_docs_versions snapshot")
            version = metadata["latest"]
        else:
            version = value
        if value == "latest" and version == "next":
            raise ValueError("Next must be selected explicitly")
        return select_version(self.catalog, version)

    def _entry(self, doc_id, version, language):
        if language not in {"ja", "en"}:
            raise ValueError("Language must be ja or en")
        try:
            return self.by_key[(version, language, doc_id)]
        except KeyError:
            raise ValueError("Document not present in the selected Docs version/language; use search_docs") from None

    def get_doc(self, doc_id, *, docs_version="latest", language="ja", section=None,
                offset=0, max_chars=12000, expected_content_sha256=None, allow_stale=False):
        if (isinstance(offset, bool) or not isinstance(offset, int) or offset < 0
                or isinstance(max_chars, bool) or not isinstance(max_chars, int) or not 256 <= max_chars <= 30000):
            raise ValueError("Use nonnegative offset and max_chars between 256 and 30000")
        version = self._version(docs_version)
        entry = self._entry(doc_id, version, language)
        document = self.client.get(entry["public_url"], allow_stale=allow_stale)
        content, sections = extract(document.text, entry["public_url"], section)
        content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
        if expected_content_sha256 and expected_content_sha256 != content_hash:
            raise ValueError("Document content changed; restart pagination from offset 0")
        if offset > len(content):
            raise ValueError("Offset exceeds the selected document length")
        end = min(offset + max_chars, len(content))
        return {"doc_id": doc_id, "docs_version": version, "language": language, "title": entry["title"],
                "section": section, "content_format": "markdown", "content": content[offset:end],
                "content_status": "available" if content else "empty",
                "offset": offset, "total_chars": len(content), "next_offset": end if end < len(content) else None,
                "truncated": end < len(content), "content_sha256": content_hash,
                "sections": sections[:100], "sections_truncated": len(sections) > 100,
                "source": {**source_info(document), "citation_url": entry["public_url"] + ("#" + urllib.parse.quote(urllib.parse.unquote(section.lstrip("#")), safe="-_") if section else "")},
                "note": ("" if content else "This published page has no readable article content. ") + "A page slice may split a code block. Retrieve all slices before treating code as a complete example. Docs availability is not solver validation."}

    def _excerpt(self, entry, query):
        try:
            document = self.client.get(entry["public_url"])
            content, _ = extract(document.text, entry["public_url"])
            if not content:
                return {"excerpt": None, "excerpt_unavailable": "Published page has no readable article content", "source": source_info(document)}
            tokens = normalized(query).split()
            plain = content.casefold()
            positions = [plain.find(token) for token in tokens if plain.find(token) >= 0]
            start = max(0, min(positions) - 150) if positions else 0
            return {"excerpt": content[start:start + 1100], "source": source_info(document)}
        except (DocsUnavailable, ValueError) as exc:
            return {"excerpt": None, "excerpt_unavailable": str(exc)}

    def search_docs(self, query, *, docs_version="latest", language="ja", device=None,
                    category=None, limit=5, include_excerpt=True):
        if not isinstance(query, str) or not query.strip() or len(query) > 500:
            raise ValueError("Query must contain 1..500 characters")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 20:
            raise ValueError("Limit must be 1..20")
        version = self._version(docs_version)
        candidates = search(self.catalog, query, version=version, language=language, category=category,
                            device=device, limit=1000)
        ranked = {entry["doc_id"]: {**entry, "match_sources": ["catalog-metadata"]} for entry in candidates}
        warnings = []
        index_source = None
        all_entries = [entry for entry in self.entries if entry["docs_version"] == version and entry["language"] == language]
        if not all_entries:
            raise ValueError("No catalog for the selected version/language")
        sample = all_entries[0]
        marker = sample["doc_id"] + ".html"
        root_url = sample["public_url"][:-len(marker)] if sample["public_url"].endswith(marker) else None
        try:
            if root_url is None:
                raise ValueError("Cannot resolve published index root")
            document = self.client.get(root_url + "searchindex.js")
            matches = term_matches(parse_sphinx(document.text), query)
            index_source = source_info(document)
            for entry in all_entries:
                if entry["doc_id"] not in matches or (category and category != entry["category"]) or (device and device not in entry["devices"]):
                    continue
                if entry["doc_id"] in ranked:
                    ranked[entry["doc_id"]]["match_sources"].append("published-sphinx-index")
                else:
                    ranked[entry["doc_id"]] = {**entry, "match_sources": ["published-sphinx-index"]}
        except (DocsUnavailable, ValueError, KeyError, TypeError) as exc:
            warnings.append("Published search index unavailable; metadata-only results: " + str(exc))
        results = sorted(ranked.values(), key=lambda entry: (
            -len(entry["match_sources"]), -int(normalized(query) in normalized(entry["title"])), entry["doc_id"]))[:limit]
        if include_excerpt:
            with ThreadPoolExecutor(max_workers=3) as pool:
                snippets = list(pool.map(lambda entry: self._excerpt(entry, query), results[:3]))
            for entry, snippet in zip(results, snippets):
                entry.update(snippet)
        return {"query": query, "docs_version": version, "language": language, "results": results,
                "total_matches": len(ranked), "index_source": index_source, "warnings": warnings,
                "search_scope": "catalog metadata/aliases and published Sphinx term index; not arbitrary full-text phrase search",
                "note": "Excerpt fetch is limited to the first three results. Use get_doc for exact sections and complete code."}

    def get_related_guides(self, *, device=None, goal=None, docs_version="latest", language="ja", limit=12):
        if not device and not goal:
            raise ValueError("Specify a device or goal")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 30:
            raise ValueError("Limit must be 1..30")
        version = self._version(docs_version)
        entries = search(self.catalog, goal or "", version=version, language=language, device=device, limit=1000)
        order = ["execution", "input", "materials", "sources-circuits", "mesh-boundaries", "time", "motion-devices", "python-api", "results"]
        entries.sort(key=lambda e: (order.index(e["category"]) if e["category"] in order else len(order), e["doc_id"]))
        return {"device": device, "goal": goal, "docs_version": version, "language": language,
                "results": entries[:limit],
                "note": "Topic relationships and reading order are guidance, not a validated device template."}
