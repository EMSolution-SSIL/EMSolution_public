"""Use the same public Docs service without an MCP host."""
import argparse
import json
import sys
from .http import DocsUnavailable, PublicClient
from .service import DocsService

def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog")
    parser.add_argument("--cache-dir")
    parser.add_argument("--offline", action="store_true")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("versions")
    query = sub.add_parser("search"); query.add_argument("query")
    get = sub.add_parser("get"); get.add_argument("doc_id")
    get.add_argument("--section"); get.add_argument("--offset", type=int, default=0)
    get.add_argument("--max-chars", type=int, default=12000); get.add_argument("--allow-stale", action="store_true")
    related = sub.add_parser("related"); related.add_argument("--device"); related.add_argument("--goal")
    for command in (query, get, related):
        command.add_argument("--version", default="latest")
        command.add_argument("--lang", default="ja", choices=["ja", "en"])
    args = parser.parse_args(argv)
    service = DocsService(catalog_path=args.catalog, client=PublicClient(cache_dir=args.cache_dir, offline=args.offline))
    try:
        if args.command == "versions":
            value = service.list_docs_versions()
        elif args.command == "search":
            value = service.search_docs(args.query, docs_version=args.version, language=args.lang)
        elif args.command == "get":
            value = service.get_doc(args.doc_id, docs_version=args.version, language=args.lang, section=args.section,
                                    offset=args.offset, max_chars=args.max_chars, allow_stale=args.allow_stale)
        else:
            value = service.get_related_guides(device=args.device, goal=args.goal, docs_version=args.version, language=args.lang)
    except (ValueError, DocsUnavailable) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(value, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
