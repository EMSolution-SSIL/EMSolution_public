"""Read-only stdio smoke test; --live additionally queries the published Docs."""
import argparse
import asyncio
import json
import os
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

def payload(result):
    if result.isError:
        raise RuntimeError(str(result.content))
    if result.structuredContent is not None:
        return result.structuredContent
    return json.loads(next(c.text for c in result.content if c.type == "text"))

async def check(python, live):
    parameters = StdioServerParameters(command=python, args=["-m", "emsolution_mcp.server"],
                                       env={**os.environ, "PYTHONUTF8": "1"})
    summary = {"stdio_connected": False, "live": live}
    async with stdio_client(parameters) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            initialized = await session.initialize()
            summary["protocol_version"] = initialized.protocolVersion
            tools = await session.list_tools()
            summary["tools"] = [t.name for t in tools.tools]
            assert len(summary["tools"]) == 4
            summary["stdio_connected"] = True
            if live:
                versions = payload(await session.call_tool("list_docs_versions", {}))
                assert versions["latest"] and any(r["version"] == "2026.09" for r in versions["releases"])
                summary["versions_source"] = versions["source"]
                found = payload(await session.call_tool("search_docs", {
                    "query": "POTNODE", "docs_version": "2026.09", "language": "ja"}))
                assert found["results"]
                summary["search_results"] = len(found["results"])
                path = "handbook/inputControl/17_11_POTNODE"
                doc = payload(await session.call_tool("get_doc", {
                    "doc_id": path, "docs_version": "2026.09", "language": "ja"}))
                assert "POTNODE" in doc["content"] and "SMAT_ID" in doc["content"]
                english = payload(await session.call_tool("get_doc", {
                    "doc_id": path, "docs_version": "2026.09", "language": "en"}))
                assert "/en/" in english["source"]["public_url"]
                related = payload(await session.call_tool("get_related_guides", {
                    "device": "pmsm", "docs_version": "next"}))
                assert related["results"]
                summary["documents"] = [doc["source"], english["source"]]
                summary["related_guides"] = len(related["results"])
    return summary

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server-python", default=sys.executable)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args(argv)
    result = asyncio.run(check(args.server_python, args.live))
    print(json.dumps(result, ensure_ascii=True, indent=2))

if __name__ == "__main__":
    main()
