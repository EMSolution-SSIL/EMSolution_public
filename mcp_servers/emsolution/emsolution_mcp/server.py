"""Local stdio MCP for searching and reading the public EMSolution Docs."""
import argparse
import asyncio
import json
import logging
from urllib.parse import unquote
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from .http import PublicClient
from .service import DocsService

def create_server(service=None):
    service = service or DocsService()
    server = FastMCP("emsolution-docs", instructions=(
        "Read-only public EMSolution Docs. Select Docs version/language explicitly; Next is opt-in. "
        "Search results are not input/solver validation. Read complete slices for code examples. "
        "The server does not access private repository source or execute a solver."))
    readonly = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True)

    @server.tool(annotations=readonly)
    async def list_docs_versions() -> dict:
        """List public Docs versions, languages and whether the bundled catalog covers them."""
        return await asyncio.to_thread(service.list_docs_versions)

    @server.tool(annotations=readonly)
    async def search_docs(query: str, docs_version: str = "latest", language: str = "ja",
                          device: str | None = None, category: str | None = None,
                          limit: int = 5, include_excerpt: bool = True) -> dict:
        """Search public Docs metadata and the published Sphinx term index; return cited matches."""
        return await asyncio.to_thread(service.search_docs, query, docs_version=docs_version, language=language,
                                       device=device, category=category, limit=limit, include_excerpt=include_excerpt)

    @server.tool(annotations=readonly)
    async def get_doc(doc_id: str, docs_version: str = "latest", language: str = "ja",
                      section: str | None = None, offset: int = 0, max_chars: int = 12000,
                      expected_content_sha256: str | None = None, allow_stale: bool = False) -> dict:
        """Read an indexed public document or section with code, citations and explicit pagination."""
        return await asyncio.to_thread(service.get_doc, doc_id, docs_version=docs_version, language=language,
                                       section=section, offset=offset, max_chars=max_chars,
                                       expected_content_sha256=expected_content_sha256, allow_stale=allow_stale)

    @server.tool(annotations=readonly)
    async def get_related_guides(device: str | None = None, goal: str | None = None,
                                  docs_version: str = "latest", language: str = "ja", limit: int = 12) -> dict:
        """Find related published settings and evaluation pages for a device/goal."""
        return await asyncio.to_thread(service.get_related_guides, device=device, goal=goal,
                                       docs_version=docs_version, language=language, limit=limit)

    @server.resource("emsolution://versions", mime_type="application/json")
    async def versions_resource() -> str:
        return json.dumps(await asyncio.to_thread(service.list_docs_versions), ensure_ascii=False)

    @server.resource("emsolution://docs/{docs_version}/{language}/{doc_id}", mime_type="application/json")
    async def document_resource(docs_version: str, language: str, doc_id: str) -> str:
        """Percent-encode slash characters in doc_id; tools also work without resource support."""
        result = await asyncio.to_thread(service.get_doc, unquote(doc_id), docs_version=docs_version, language=language)
        return json.dumps(result, ensure_ascii=False)

    return server

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", help="An operator-selected public Docs catalog JSON")
    parser.add_argument("--cache-dir", help="Optional cache for public pages; default is memory only")
    parser.add_argument("--cache-ttl", type=int, default=3600)
    parser.add_argument("--timeout", type=int, default=20)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING)
    client = PublicClient(cache_dir=args.cache_dir, ttl=args.cache_ttl, timeout=args.timeout, offline=args.offline)
    create_server(DocsService(catalog_path=args.catalog, client=client)).run(transport="stdio")

if __name__ == "__main__":
    main()
