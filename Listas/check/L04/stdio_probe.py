"""L04 Questions 6 and 8: talk raw JSON-RPC 2.0 over stdio to server.py (newline-delimited JSON), and show
that a server printing to stdout corrupts the stream. Run with an interpreter that has mcp>=2:
python stdio_probe.py"""
import json, subprocess, sys, pathlib

HERE = pathlib.Path(__file__).parent


def session(server_args: list[str]) -> list[str]:
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                    "clientInfo": {"name": "probe", "version": "0.1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "issues_search", "arguments": {"query": "login", "limit": 500}}},
    ]
    # Request/response in lockstep, stdin kept open until the last reply (closing it early races the server).
    p = subprocess.Popen([sys.executable, *server_args], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True, cwd=HERE)
    lines = []
    for m in msgs:
        p.stdin.write(json.dumps(m) + "\n"); p.stdin.flush()
        if "id" in m:                                  # requests get a reply; notifications do not
            while True:
                line = p.stdout.readline().rstrip("\n")
                lines.append(line)
                try:
                    if json.loads(line).get("id") == m["id"]:
                        break
                except json.JSONDecodeError:
                    pass                               # stray non-JSON line: keep reading
    p.stdin.close()
    lines += [l.rstrip("\n") for l in p.stdout.readlines()]   # anything flushed at exit
    p.wait(timeout=30)
    return [l for l in lines if l]


if __name__ == "__main__":
    lines = session(["server.py"])
    replies = [json.loads(l) for l in lines]
    assert len(replies) == 3
    init, tools, call = replies[:3]
    print("initialize ->", init["result"]["protocolVersion"], init["result"]["serverInfo"]["name"],
          "capabilities:", sorted(init["result"]["capabilities"]))
    print("tools/list ->", [t["name"] for t in tools["result"]["tools"]])
    print("tools/call ->", call["result"]["content"][0]["text"])
    assert call["result"]["content"][0]["text"].startswith("Error: limit must be 1-50; got 500.")
    # A server that prints a debug line to stdout before serving: the client sees non-JSON on the wire.
    def non_json(lines):
        out = []
        for l in lines:
            try: json.loads(l)
            except json.JSONDecodeError: out.append(l)
        return out
    # (a) print() at import time, before the transport starts: the buffered line reaches the wire.
    bad = session(["-c", "import sys; sys.path.insert(0, '.'); print('debug: starting'); "
                         "import server; server.mcp.run()"])
    print("print before run(): non-JSON lines on the wire:", non_json(bad))
    assert non_json(bad) == ["debug: starting"]
    # (b) print() inside a tool while serving also reaches the wire (observed with mcp 2.3.0 on Windows).
    inside = session(["-c", "import sys; sys.path.insert(0, '.'); import server, issues_tool\n"
                            "def noisy(**kw):\n    print('debug: in tool')\n    return 'ok'\n"
                            "server.mcp.remove_tool('issues_search')\n"
                            "server.mcp.tool(name='issues_search')(lambda query: (print('debug: in tool'), 'ok')[1])\n"
                            "server.mcp.run()"])
    print("print inside a tool: non-JSON lines on the wire:", non_json(inside))
    assert non_json(inside) == ["debug: in tool"], inside
    print("stdio_probe: all assertions passed")
