# Lab 04 - Build a custom MCP server and cut its context cost

> **Unit rule file** - `rules/04_tool-use-mcp.md`
> **Deck** - `Aula/class-04/class-04-tool-use-mcp.pdf`
> **Language** - Python (official MCP Python SDK)
> **Model-course link** - CS146S Fall 2025 Week 3 assignment *Build a Custom MCP Server* https://github.com/mihail911/modern-software-dev-assignments/blob/master/week3/assignment.md

## Goal

Build an MCP server that wraps a real API, with authentication, as the CS146S assignment
asks. Then treat its tool descriptions and outputs as a token budget: measure what they
cost the agent and cut that cost by half without losing task success.

## Setup

- Hardware: any laptop. OS: any, Python 3.11+.
- MCP client: Claude Code (register the server in a local `.mcp.json` or with
  `claude mcp add`), or the MCP Inspector for manual calls.
- Keys: the wrapped API's key and `ANTHROPIC_API_KEY` in `.env` (names only in
  `.env.example`); the server reads them from the environment, never from tool arguments,
  and never returns them in output.
- Data: a public API with a free tier (weather, GitHub issues, a package registry).
- Cost: the 10-task run is repeated twice (before and after); keep tasks short.

## Tasks

1. Read how this repo frames tools: `rules/agents.md` (tool design, delegation limits) and
   `.claude/skills/agentforge/SKILL.md`; look at the `tools:` line of each
   `.claude/agents/*.md` file (least privilege per subagent).
2. Complete the CS146S week3 assignment: a server with at least 3 tools (and a resource or
   prompt if the assignment asks), stdio or HTTP transport, and auth as the assignment
   specifies.
3. Write a fixed 10-task set (`tasks.md`) that needs the server, each with a pass check you
   can apply without judgment (a value, a file written, a count).
4. Baseline: run the 10 tasks in fresh sessions. Record pass/fail and measure the tokens of
   (a) the tool descriptions/schemas the client loads, and (b) every tool output. Use the
   token-counting endpoint, or `tools/token_report.py` as a model of how to count.
5. Cut: shorter descriptions, fewer and higher-level tools, paginated or filtered outputs,
   IDs instead of blobs, concise vs detailed response modes, actionable error messages.
6. Rerun the same 10 tasks.
7. Run MCP servers the way you will in real projects (commands and scopes:
   `rules/04_tool-use-mcp.md`, "Running MCP servers in practice"):
   a. Debug your server in the MCP Inspector (`npx @modelcontextprotocol/inspector` or
      `mcp dev server.py`) and call each tool by hand.
   b. Register it at `local` scope with `claude mcp add <name> -e TOKEN=... -- python server.py`;
      confirm with `claude mcp list` and `/mcp`.
   c. Add one third-party server you would use for programming (e.g. GitHub or a docs-search
      server) at `local` scope, and one at `project` scope so it lands in `.mcp.json`; check that
      no secret ended up in `.mcp.json`.
   d. Write `servers.json` with only your server and run one task headless:
      `claude -p "<task>" --mcp-config servers.json --strict-mcp-config`. Compare its input
      tokens with the same task run with every server connected.

## Measurable target

| Quantity | Baseline | After | Ratio |
|---|---|---|---|
| Tool description + schema tokens | measure it | measure it | after / before |
| Total tool-output tokens over 10 tasks | measure it | measure it | after / before |
| Tasks passed (out of 10) | measure it | measure it | — |
| Input tokens of one headless task: all servers vs `--strict-mcp-config` (task 7d) | measure it | measure it | strict / all |

Target: combined description + output tokens at most 0.5 of baseline, with tasks passed no
lower than baseline. Depends on the API, the client and the model; report all three.

## Deliverable

`Labs/lab-04-tool-use-mcp/`: `server/` (code, `requirements.txt`, README on how to run),
`tasks.md`, `RESULTS.md` (table above, list of every cut and its effect), `transcript/`,
`REFLECTION.md` (300 words, without AI). The Lab 10 red-team reuses this server.

## Readings

- Biswas & Talukdar, *Building Agentic AI Systems*: ch 5 (Understanding tool use; Integrating tool use and planning).
- Gamma et al., *Design Patterns*: ch 4 (Structural Patterns: Adapter, Facade, Proxy), ch 5 (Behavioral Patterns: Command) — tools as adapters over existing APIs.
- MCP specification https://modelcontextprotocol.io/specification/latest · intro https://modelcontextprotocol.io/docs/getting-started/intro
- Reference servers https://github.com/modelcontextprotocol/servers
- Anthropic, *Writing effective tools for agents* https://www.anthropic.com/engineering/writing-tools-for-agents
- Anthropic, *Code execution with MCP* https://www.anthropic.com/engineering/code-execution-with-mcp
- *APIs don't make good MCP tools* https://www.reillywood.com/blog/apis-dont-make-good-mcp-tools/

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.
