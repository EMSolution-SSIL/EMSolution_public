import dataclasses
import hashlib
import json
from pathlib import Path
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

from emsolution_mcp.catalog import term_matches
from emsolution_mcp.html import extract
from emsolution_mcp.http import BASE, MAX_BYTES, DocsUnavailable, PublicClient, PublicRedirects, check_public_url
from emsolution_mcp.service import DocsService
from fixtures import FakeClient, HTML, catalog

class Response:
    def __init__(self, url, body):
        self.url, self.body = url, body
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def read(self, count): return self.body[:count]

class Opener:
    def __init__(self, body=b"public text", error=None):
        self.body, self.error, self.calls = body, error, []
    def open(self, request, timeout):
        self.calls.append(request.full_url)
        if self.error: raise self.error
        return Response(request.full_url, self.body)

class HttpTests(unittest.TestCase):
    def test_only_published_root(self):
        for url in ["http://emsolution-ssil.github.io/EMSolutionDocs/index.html",
                    "https://example.com/", BASE + "../other",
                    BASE + "%2e%2e/other", BASE + "x?url=secret", BASE + "x#section",
                    "https://emsolution-ssil.github.io/another-site/"]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                check_public_url(url)
    def test_redirect_outside_root_is_rejected_before_following(self):
        with self.assertRaises(ValueError):
            PublicRedirects().redirect_request(urllib.request.Request(BASE), None, 302, "Found", {}, "https://example.com")
    def test_network_then_fresh_memory_cache(self):
        opener = Opener()
        client = PublicClient(opener=opener)
        self.assertEqual(client.get(BASE + "index.html").cache_status, "network")
        self.assertEqual(client.get(BASE + "index.html").cache_status, "fresh-cache")
        self.assertEqual(len(opener.calls), 1)
    def test_disk_cache_works_without_network(self):
        with tempfile.TemporaryDirectory() as temp:
            PublicClient(cache_dir=temp, opener=Opener()).get(BASE + "index.html")
            other = PublicClient(cache_dir=temp, offline=True)
            self.assertEqual(other.get(BASE + "index.html").text, "public text")
    def test_stale_requires_explicit_request(self):
        client = PublicClient(opener=Opener())
        document = client.get(BASE + "index.html")
        client.memory[document.url] = dataclasses.replace(document, fetched_at=time.time() - 10000)
        client.offline = True
        with self.assertRaises(DocsUnavailable): client.get(document.url)
        self.assertEqual(client.get(document.url, allow_stale=True).cache_status, "stale-cache")
    def test_corrupt_disk_cache_is_not_returned(self):
        with tempfile.TemporaryDirectory() as temp:
            client = PublicClient(cache_dir=temp, opener=Opener())
            client.get(BASE + "index.html")
            path = next(Path(temp).glob("*.json"))
            value = json.loads(path.read_text(encoding="utf-8")); value["text"] = "changed"
            path.write_text(json.dumps(value), encoding="utf-8")
            with self.assertRaises(DocsUnavailable):
                PublicClient(cache_dir=temp, offline=True).get(BASE + "index.html")
    def test_invalid_cache_timestamp_is_not_returned(self):
        with tempfile.TemporaryDirectory() as temp:
            PublicClient(cache_dir=temp, opener=Opener()).get(BASE + "index.html")
            path = next(Path(temp).glob("*.json"))
            value = json.loads(path.read_text(encoding="utf-8")); value["fetched_at"] = float("nan")
            path.write_text(json.dumps(value), encoding="utf-8")
            with self.assertRaises(DocsUnavailable):
                PublicClient(cache_dir=temp, offline=True).get(BASE + "index.html")
    def test_cache_storage_failure_does_not_hide_successful_fetch(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "not-a-directory"; path.write_text("existing", encoding="utf-8")
            client = PublicClient(cache_dir=path, opener=Opener())
            result = client.get(BASE + "index.html")
            self.assertEqual(result.text, "public text")
            self.assertEqual(result.cache_status, "network-memory-only")
            self.assertEqual(client.get(BASE + "index.html").cache_status, "fresh-cache")
    def test_oversized_response_is_rejected(self):
        with self.assertRaises(DocsUnavailable):
            PublicClient(opener=Opener(b"x" * (MAX_BYTES + 1))).get(BASE + "index.html")
    def test_http_failure_is_reported(self):
        error = urllib.error.HTTPError(BASE + "missing.html", 404, "missing", {}, None)
        with self.assertRaisesRegex(DocsUnavailable, "404"):
            PublicClient(opener=Opener(error=error)).get(BASE + "missing.html")

class HtmlTests(unittest.TestCase):
    def test_main_article_and_code_are_preserved(self):
        content, sections = extract(HTML, BASE + "index.html")
        self.assertNotIn("not included", content)
        self.assertIn('  "SMAT_ID": 10,', content)
        self.assertIn("H < 0 and A & B", content)
        self.assertEqual([s["id"] for s in sections], ["overview", "values"])
        self.assertNotIn("¶", content)
    def test_section_isolation(self):
        content, _ = extract(HTML, BASE + "index.html", "values")
        self.assertIn('"SMAT_ID"', content)
        self.assertNotIn("Long public paragraph", content)
    def test_ordered_list_numbers_are_kept(self):
        content, _ = extract('<main><ol start="3"><li>Third</li><li>Fourth</li></ol></main>', BASE)
        self.assertIn("3. Third", content)
        self.assertIn("4. Fourth", content)
    def test_table_values_and_header_are_kept(self):
        content, _ = extract('<main><table><tr><th>ID</th><th>Value</th></tr><tr><td>10</td><td>0.1</td></tr></table></main>', BASE)
        self.assertIn("| ID | Value |\n| --- | --- |\n| 10 | 0.1 |", content)
    def test_code_in_highlight_table_ignores_line_numbers(self):
        source = '<main><table><tr><td class="linenos"><pre>1\n2</pre></td><td><pre>alpha\nbeta\n</pre></td></tr></table></main>'
        content, _ = extract(source, BASE)
        self.assertIn("alpha\nbeta", content)
        self.assertNotIn("1\n2", content)
    def test_missing_section(self):
        with self.assertRaises(ValueError): extract(HTML, BASE, "not-present")
    def test_empty_published_article_is_distinguished(self):
        content, sections = extract("<main> </main>", BASE)
        self.assertEqual(content, "")
        self.assertEqual(sections, [])
    def test_missing_article(self):
        with self.assertRaises(ValueError): extract("<html><body>missing</body></html>", BASE)
    def test_entities_and_angle_brackets_in_code(self):
        content, _ = extract('<main><pre>x &lt; y\nA &amp; B\n</pre></main>', BASE)
        self.assertIn("x < y\nA & B", content)

class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.client = FakeClient()
        self.service = DocsService(catalog=catalog(), client=self.client)
    def test_live_versions(self):
        result = self.service.list_docs_versions()
        self.assertEqual(result["latest"], "2026.09")
        self.assertEqual(len(result["releases"]), 2)
    def test_versions_fallback_is_explicit(self):
        service = DocsService(catalog=catalog(), client=FakeClient([BASE + "versions.json"]))
        self.assertIn("live_metadata_unavailable", service.list_docs_versions()["source"])
    def test_latest_document_is_stable_version(self):
        result = self.service.get_doc("index")
        self.assertEqual(result["docs_version"], "2026.09")
        self.assertNotIn("/next/", result["source"]["public_url"])
    def test_unavailable_latest_requires_explicit_version(self):
        service = DocsService(catalog=catalog(), client=FakeClient([BASE + "versions.json"]))
        with self.assertRaisesRegex(DocsUnavailable, "explicit version"):
            service.get_doc("index")
        self.assertEqual(service.get_doc("index", docs_version="2026.09")["docs_version"], "2026.09")
    def test_section_citation_points_to_selected_anchor(self):
        result = self.service.get_doc("index", docs_version="2026.09", section="values")
        self.assertTrue(result["source"]["citation_url"].endswith("#values"))
        self.assertIn("SMAT_ID", result["content"])
    def test_latest_cannot_silently_become_next(self):
        value = json.loads(self.client.values[BASE + "versions.json"]); value["latest"] = "next"
        self.client.values[BASE + "versions.json"] = json.dumps(value)
        with self.assertRaisesRegex(ValueError, "explicitly"):
            self.service.get_doc("index")
        self.assertEqual(self.service.get_doc("index", docs_version="next")["docs_version"], "next")
    def test_operator_catalog_cannot_enable_another_origin(self):
        value = catalog(); value["entries"][0]["public_url"] = "https://example.com/private.html"
        with self.assertRaises(ValueError):
            DocsService(catalog=value, client=self.client)
    def test_no_cross_version_fallback(self):
        with self.assertRaises(ValueError):
            self.service.get_doc("index", docs_version="missing")
    def test_no_arbitrary_doc_or_url(self):
        for doc_id in ["../private", "https://example.com", "missing"]:
            with self.subTest(doc_id=doc_id), self.assertRaises(ValueError):
                self.service.get_doc(doc_id, docs_version="2026.09")
    def test_language_is_pinned(self):
        result = self.service.get_doc("index", docs_version="next", language="en")
        self.assertIn("/next/en/", result["source"]["public_url"])
    def test_search_uses_body_term_index(self):
        result = self.service.search_docs("UniqueBodyTerm", docs_version="2026.09")
        self.assertEqual(result["results"][0]["doc_id"], "handbook/inputControl/17_11_POTNODE")
        self.assertIn("published-sphinx-index", result["results"][0]["match_sources"])
        self.assertIn("UniqueBodyTerm", result["results"][0]["excerpt"])
    def test_search_metadata_when_index_unavailable(self):
        url = BASE + "2026.09/searchindex.js"
        result = DocsService(catalog=catalog(), client=FakeClient([url])).search_docs("POTNODE", docs_version="2026.09")
        self.assertTrue(result["results"])
        self.assertTrue(result["warnings"])
    def test_excerpt_failure_does_not_fake_content(self):
        url = BASE + "2026.09/handbook/inputControl/17_11_POTNODE.html"
        result = DocsService(catalog=catalog(), client=FakeClient([url])).search_docs("POTNODE", docs_version="2026.09")
        self.assertIsNone(result["results"][0]["excerpt"])
        self.assertIn("excerpt_unavailable", result["results"][0])
    def test_filters_and_limit(self):
        self.assertEqual(self.service.search_docs("POTNODE", device="transformer")["results"], [])
        result = self.service.search_docs("節点", device="pmsm", limit=1)
        self.assertEqual(len(result["results"]), 1)
    def test_invalid_search(self):
        for kwargs in [{"query": ""}, {"query": "x", "limit": 0}, {"query": "x", "limit": 21}]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.service.search_docs(**kwargs)
    def test_pagination_reassembles_content(self):
        offset, parts, expected = 0, [], None
        while True:
            page = self.service.get_doc("index", docs_version="2026.09", offset=offset,
                                        max_chars=512, expected_content_sha256=expected)
            expected = page["content_sha256"]; parts.append(page["content"])
            if page["next_offset"] is None: break
            offset = page["next_offset"]
        full = self.service.get_doc("index", docs_version="2026.09", max_chars=30000)
        self.assertEqual("".join(parts), full["content"])
    def test_changed_content_during_pagination(self):
        with self.assertRaisesRegex(ValueError, "changed"):
            self.service.get_doc("index", expected_content_sha256="0" * 64)
    def test_invalid_pagination(self):
        for kwargs in [{"offset": -1}, {"offset": 100000}, {"max_chars": 255}, {"max_chars": 30001}]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.service.get_doc("index", **kwargs)
    def test_related_guides(self):
        result = self.service.get_related_guides(device="pmsm")
        self.assertTrue(result["results"])
        with self.assertRaises(ValueError): self.service.get_related_guides()
    def test_empty_document_has_source_and_explicit_status(self):
        self.client.values[BASE + "2026.09/index.html"] = "<main> </main>"
        result = self.service.get_doc("index", docs_version="2026.09")
        self.assertEqual(result["content_status"], "empty")
        self.assertEqual(result["content"], "")
        self.assertIn("no readable article", result["note"])
        self.assertEqual(result["source"]["public_url"], BASE + "2026.09/index.html")
    def test_document_failure_is_reported(self):
        service = DocsService(catalog=catalog(), client=FakeClient([BASE + "2026.09/index.html"]))
        with self.assertRaises(DocsUnavailable):
            service.get_doc("index", docs_version="2026.09")
    def test_term_index_is_intersection(self):
        index = {"docnames": ["a", "b"], "terms": {"alpha": [0, 1], "beta": 1}}
        self.assertEqual(term_matches(index, "alpha beta"), {"b"})
    def test_packaged_catalog_matches_repository_source(self):
        package = Path(__file__).resolve().parents[1]
        root = package.parents[1]
        self.assertEqual(json.loads((package / "emsolution_mcp/data/catalog.json").read_text(encoding="utf-8")),
                         json.loads((root / "docs/catalog.json").read_text(encoding="utf-8")))

if __name__ == "__main__":
    unittest.main()
