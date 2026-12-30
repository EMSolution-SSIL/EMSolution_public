from fixtures import FakeClient, catalog
from emsolution_mcp.server import create_server
from emsolution_mcp.service import DocsService

if __name__ == "__main__":
    create_server(DocsService(catalog=catalog(), client=FakeClient())).run(transport="stdio")
