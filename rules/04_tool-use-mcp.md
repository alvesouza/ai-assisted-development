# Unit 04 - Tool use and the Model Context Protocol

> **Class** - 04 (deck: Aula/class-04/class-04-tool-use-mcp.pdf; lab: Labs/lab-04-tool-use-mcp/)
> **Main book** - Biswas & Talukdar (2025) ch 5 Enabling Tool Use and Planning in Agents (understanding tool use; integrating tool use and planning)
> **Other refs** - Berryman & Ziegler, *Prompt Engineering for LLMs* (2024) Ch. 8 Conversational Agency (LLMs Trained for Tool Usage, Guidelines for Tool Definitions); Gamma, Helm, Johnson & Vlissides, *Design Patterns* ch 4 Structural Patterns (Adapter, Facade, Proxy), ch 5 Behavioral Patterns (Command); MCP specification <https://modelcontextprotocol.io/specification/latest>; MCP intro <https://modelcontextprotocol.io/docs/getting-started/intro>; reference servers <https://github.com/modelcontextprotocol/servers>; Anthropic, *Writing effective tools for agents* <https://www.anthropic.com/engineering/writing-tools-for-agents>; *Code execution with MCP* <https://www.anthropic.com/engineering/code-execution-with-mcp>; Wood, *APIs don't make good MCP tools* <https://www.reillywood.com/blog/apis-dont-make-good-mcp-tools/>; MCP server authentication (Cloudflare) <https://developers.cloudflare.com/agents/guides/remote-mcp-server/#add-authentication>; MCP Registry <https://blog.modelcontextprotocol.io/posts/2025-09-08-mcp-registry-preview/>; Cloudflare, *Enterprise MCP* <https://blog.cloudflare.com/enterprise-mcp>
> **Model course** - Stanford CS146S F25 Wk 2 ("Building a custom MCP server") and Wk 3 assignment *Build a Custom MCP Server*; F26 Wk 2 ("Full introduction to MCP and tool-calling"); F26 Wk 3–4 (skills vs MCP debate)

---
## Learning goals

1. Design a tool for an agent: name, description, input schema, output shape, error messages,
   and its token cost.
2. Explain the MCP architecture (host, client, server), its primitives (tools, resources,
   prompts) and its transports (stdio, Streamable HTTP).
3. Build an MCP server in Python that wraps a real API, with authentication for remote use.
4. Measure the context a toolset consumes (definitions + typical outputs) and cut it without
   losing task success.
5. Choose between an MCP server, a CLI the agent calls through bash, and a skill.

## Key concepts

**Tool calling.** The model receives tool definitions (name, description, JSON Schema for the
input), emits a structured call, the host executes it and returns a result. The model never runs
anything itself; the host is the security boundary. Tool definitions are part of the prompt
prefix and are paid for on every turn.

**Tool design principles** (*Writing effective tools for agents*; Wood):
- *Fewer, task-shaped tools* over a 1:1 mirror of a REST API. `schedule_meeting(attendees, …)`
  beats `list_users` + `list_events` + `create_event`. An API is designed for programs that know
  what they want; an agent needs tools that match its tasks.
- *Namespacing*: prefix related tools (`github_search_issues`) so selection is unambiguous.
- *Meaningful outputs*: return names and human-readable fields, not opaque UUIDs only; offer a
  `response_format` ("concise" / "detailed") when both are needed.
- *Token efficiency*: paginate, filter and truncate with sensible defaults; say in the output
  that results were truncated and how to get more.
- *Actionable errors*: "`date` must be ISO-8601, e.g. 2026-12-11; got '12/11'" lets the model
  recover; a stack trace does not.
- *Descriptions as onboarding docs*: write them for a new colleague — what it does, when to use
  it, what the parameters mean, examples. Evaluate and iterate on them like code (Unit 11).

**Design-pattern view (GoF).** A tool is an *Adapter* (converts an existing API to the interface
the agent expects) or a *Facade* (one simple entry point over a subsystem); an MCP server that
adds auth, rate limiting or logging in front of an API is a *Proxy*; a tool call is a *Command*
object (request reified as data: it can be logged, queued, approved, undone or replayed).

**MCP architecture.** A *host* (Claude Code, an IDE) runs one *client* per *server*. Messages
are JSON-RPC 2.0. Server primitives: *tools* (model-invoked actions), *resources* (data the
application can attach as context, addressed by URI), *prompts* (user-invoked templates).
Client features include sampling and roots. Lifecycle: `initialize` (capability negotiation)
→ operation → shutdown. Transports: *stdio* (local subprocess; inherits the user's privileges)
and *Streamable HTTP* (remote; authorization based on OAuth 2.1 in the spec).

**Token economics.** Every connected server's tool definitions sit in the context window before
the first user message. *Code execution with MCP* proposes presenting tools as code APIs on a
filesystem that the agent discovers on demand and calls from code, so definitions load only
when needed and large intermediate results stay in the execution environment rather than in the
context. This is progressive disclosure (Unit 05) applied to tools.

**MCP vs CLI vs skill.** *CLI via bash*: zero standing context cost, the model may already know
it (git, gh, dotnet), composable with pipes; needs a shell and good `--help`. *Skill*: a folder
with `SKILL.md` instructions and scripts, loaded on demand; best for procedures and know-how.
*MCP server*: typed tools with auth, usable from any MCP host, good for remote services and
for exposing data that needs credentials the agent should not see. CS146S F26 Wk 4 reads both
sides (*I Still Prefer MCP Over Skills*).

**Running MCP servers in practice (Claude Code).** Commands as printed by `claude mcp --help`
on the version installed on 2026-12-11; re-check `--help` on yours.
- *Add a local (stdio) server*: `claude mcp add <name> -e KEY=value -- <command> [args]`, e.g.
  `claude mcp add weather -e WEATHER_TOKEN=... -- python Labs/lab-04-tool-use-mcp/server.py`.
  Claude Code starts the process and talks JSON-RPC over its stdin/stdout.
- *Add a remote server*: `claude mcp add --transport http <name> <url>` (add `--header
  "Authorization: Bearer ..."` or let `/mcp` run the OAuth flow inside a session).
- *Scopes* (`-s`): `local` (default; you, this project), `project` (written to `.mcp.json` at the
  repo root, committed, so the team shares it; each user approves it on first use), `user` (you,
  every project). Put secrets in environment variables, never in `.mcp.json`.
- *Inspect*: `claude mcp list` (health-checks servers), `claude mcp get <name>`,
  `claude mcp remove <name>`; inside a session, `/mcp` shows status, tools and auth.
- *Per-run config*: `claude -p ... --mcp-config servers.json --strict-mcp-config` loads only the
  servers in that file — use it for headless and CI runs and for giving each subagent or
  worktree session its own small toolset.
- *Develop and debug a server*: the MCP Inspector (`npx @modelcontextprotocol/inspector`, or
  `mcp dev server.py` with the Python SDK's CLI extra) lists tools and lets you call them by
  hand before any model sees them. Logs go to stderr: printing to stdout corrupts a stdio stream.
- *Pick few*: every connected server's tool definitions are standing context (see token
  economics above). Connect the servers a task needs (e.g. GitHub, a database, docs search,
  browser automation for UI work), not every server you own; disable the rest per project.

**Security preview (Unit 10).** An MCP server is code you run with your privileges; tool
descriptions and tool outputs are untrusted text that can carry prompt injection; remote
servers need auth and least privilege; pin versions of third-party servers.

## Common pitfalls

- Wrapping every REST endpoint as a tool: dozens of definitions, poor selection, high cost.
- Returning whole JSON payloads when the agent needs three fields.
- Errors that say "400 Bad Request" with no field name or example.
- Vague descriptions ("gets data") that make the model guess when to call the tool.
- Changing the tool list mid-conversation, which invalidates the prompt cache
  (`rules/context.md` #15).
- Shipping a remote server without auth, or with one all-powerful token.
- Measuring success by "the tool works when I call it" rather than "the agent picks and uses it
  correctly on a task set".

## Code patterns

MCPServer (official Python SDK `mcp` 2.x; called FastMCP in 1.x) wrapping an API with task-shaped tools:

```python
from mcp.server.mcpserver import MCPServer   # mcp>=2 (was FastMCP in mcp 1.x)
import httpx, os

mcp = MCPServer("weather")
API = "https://api.weather.example/v1"          # placeholder: use the API you chose in Lab 04

@mcp.tool()
def weather_forecast(city: str, days: int = 3) -> str:
    """Daily forecast for a city. Use for questions about upcoming weather.
    city: city name, e.g. "Lisbon". days: 1-7 (default 3).
    Returns one line per day: date, min/max in Celsius, precipitation chance."""
    if not 1 <= days <= 7:
        return f"Error: days must be 1-7, got {days}. Retry with a value in range."
    r = httpx.get(f"{API}/forecast", params={"q": city, "days": days},
                  headers={"Authorization": f"Bearer {os.environ['WEATHER_TOKEN']}"}, timeout=10)
    if r.status_code == 404:
        return f"Error: unknown city '{city}'. Try the English name or add the country."
    r.raise_for_status()
    return "\n".join(f"{d['date']}: {d['min']}..{d['max']} C, rain {d['pop']}%"
                     for d in r.json()["days"])

if __name__ == "__main__":
    mcp.run()                                    # stdio transport by default
```

Measure the standing cost of a toolset (definitions are input tokens on every turn):

```python
n = client.messages.count_tokens(model=MODEL, tools=TOOLS,
        messages=[{"role": "user", "content": "hi"}]).input_tokens
```

## Self-check questions

1. Why is a 1:1 mapping of REST endpoints to tools usually a bad toolset? Give a better shape.
2. Which GoF pattern describes an MCP server that adds auth and logging in front of an API?
3. What are the three MCP server primitives, and who decides when each is used?
4. Name the two standard transports and the security difference between them.
5. How does presenting tools as code APIs reduce context use?
6. When would you ship a CLI plus a skill instead of an MCP server?
7. Rewrite the error "invalid input" for a `create_issue(title, labels)` tool so an agent can recover.
8. Which `claude mcp add` scope do you use for a server the whole team needs, where does its
   config live, and where does its token go?
9. Your stdio server works in the Inspector but hangs in Claude Code. What is the first thing
   to check in its code?
