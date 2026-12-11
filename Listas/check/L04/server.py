"""L04 Question 9: expose issues_search as an MCP tool (Python SDK mcp 2.x: MCPServer; in mcp 1.x the
same class was FastMCP in mcp.server.fastmcp). Run as a stdio server: python server.py
Self-test without a client: python server.py --selftest  (needs `pip install "mcp>=2"`)."""
import asyncio, sys
from mcp.server.mcpserver import MCPServer
from issues_tool import issues_search

mcp = MCPServer("issues")
mcp.tool()(issues_search)            # name, description and input schema come from the signature + docstring


async def selftest() -> None:
    tools = await mcp.list_tools()
    t = tools[0]
    props = t.input_schema["properties"]
    assert t.name == "issues_search" and t.input_schema["required"] == ["query"]
    assert set(props) == {"query", "state", "limit", "cursor", "response_format"}
    assert props["limit"]["default"] == 10 and t.description.startswith("Search issues")
    r = await mcp.call_tool("issues_search", {"query": "login", "limit": 2})
    print("schema properties:", sorted(props), "| required:", t.input_schema["required"])
    print("call result:", r)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        asyncio.run(selftest())
        print("server: all assertions passed")
    else:
        mcp.run()                    # stdio transport by default; log to stderr only, never print()
