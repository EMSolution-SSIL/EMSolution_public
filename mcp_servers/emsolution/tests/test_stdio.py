import json
import os
from pathlib import Path
import sys
import unittest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent

def payload(result):
    if result.structuredContent is not None:
        return result.structuredContent
    return json.loads(next(c.text for c in result.content if c.type == "text"))

class StdioTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_stdio_tools_and_resources(self):
        env = {**os.environ, "PYTHONUTF8": "1"}
        parameters = StdioServerParameters(command=sys.executable,
                    args=[str(ROOT / "stdio_fixture_server.py")], env=env)
        async with stdio_client(parameters) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                tools = await session.list_tools()
                self.assertEqual({t.name for t in tools.tools}, {
                    "list_docs_versions", "search_docs", "get_doc", "get_related_guides"})
                self.assertTrue(all(t.annotations.readOnlyHint for t in tools.tools))
                versions = payload(await session.call_tool("list_docs_versions", {}))
                self.assertEqual(versions["latest"], "2026.09")
                search = payload(await session.call_tool("search_docs", {
                    "query": "UniqueBodyTerm", "docs_version": "2026.09"}))
                self.assertEqual(search["results"][0]["doc_id"], "handbook/inputControl/17_11_POTNODE")
                doc = payload(await session.call_tool("get_doc", {
                    "doc_id": "handbook/inputControl/17_11_POTNODE", "docs_version": "2026.09",
                    "section": "values"}))
                self.assertIn('  "SMAT_ID": 10,', doc["content"])
                related = payload(await session.call_tool("get_related_guides", {"device": "pmsm"}))
                self.assertTrue(related["results"])
                invalid = await session.call_tool("get_doc", {"doc_id": "not-existing", "docs_version": "2026.09"})
                self.assertTrue(invalid.isError)
                resources = await session.list_resource_templates()
                self.assertEqual(len(resources.resourceTemplates), 1)
                version_resource = await session.read_resource("emsolution://versions")
                self.assertEqual(json.loads(version_resource.contents[0].text)["latest"], "2026.09")
                resource = await session.read_resource(
                    "emsolution://docs/2026.09/ja/handbook%2FinputControl%2F17_11_POTNODE")
                self.assertIn("SMAT_ID", json.loads(resource.contents[0].text)["content"])

if __name__ == "__main__":
    unittest.main()
