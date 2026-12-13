---
quiz: "Class 04 — Tool Use and the Model Context Protocol: concepts"
tags:
  tool-design: "Designing tools for agents"
  mcp-architecture: "MCP architecture, primitives and transports"
  mcp-practice: "Choosing, scoping and securing MCP servers"
---

## tool-design

Q: An agent must book meetings through a calendar REST API. Which toolset follows the guidance on writing tools for agents?
- One task-shaped tool such as schedule_meeting that takes the attendees and a time window
- One tool per REST endpoint, such as list_users, list_events and create_event, for coverage
- One generic http_request tool, so the agent can call any endpoint with any method it likes
- One tool per HTTP verb, such as get, post and delete, so the schema mirrors the protocol
<!-- YW5zOjA= -->
> Fewer, task-shaped tools beat a 1:1 mirror of a REST API: fewer calls, fewer tokens, fewer chances to go wrong. An API is built for programs that already know what they want; a tool is for a reader that pays per token and must decide. Mirroring every endpoint is the first listed pitfall: dozens of definitions, poor selection, high cost.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool design principles) and Common pitfalls; Wood, *APIs don't make good MCP tools*; Biswas & Talukdar (2025) ch 5 Enabling Tool Use and Planning in Agents

Q: An agent calls a create_issue tool with a bad labels argument. Which error text best lets it recover on the next call?
- "400 Bad Request", passed through unchanged from the upstream API with its headers
- "Traceback: KeyError in handler.py line 88", the full stack trace from the server
- "labels must be a list of existing label names, e.g. ['bug']; got 'bug,urgent'"
- "Invalid input. Check your arguments and then try the call again with valid values"
<!-- YW5zOjI= -->
> Errors that teach name the field, the expected format and an example, and echo what was received, so the model can fix the call. "400 Bad Request" with no field name or example is a listed pitfall, and a stack trace tells the model where the server broke, not what to send instead.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool design principles: actionable errors) and Common pitfalls; Anthropic, *Writing effective tools for agents*; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 8 Conversational Agency ("Guidelines for Tool Definitions": dealing with tool errors)

Q: An MCP server sits in front of a vendor API and adds authentication, rate limiting and audit logging. Which Gang-of-Four pattern names that role?
- Adapter, which converts the API's interface into the tool schema that the agent expects
- Facade, which gives one simple entry point over a subsystem of several related services
- Proxy, which controls access to the real object through auth, limits and audit records
- Command, which turns each request into an object that can be logged, queued or replayed
<!-- YW5zOjI= -->
> A Proxy stands in front of the real object and controls access to it: auth, rate limits, redaction, audit logs. Adapter is the closest distractor, but it converts an interface rather than guarding access; a tool call itself is the Command.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Design-pattern view); Gamma, Helm, Johnson & Vlissides, *Design Patterns* ch 4 Structural Patterns (Adapter, Facade, Proxy), ch 5 Behavioral Patterns (Command)

## mcp-architecture

Q: Among the MCP server primitives, which one is invoked by the model on its own initiative?
- Resources, which the model fetches by URI whenever it decides that it needs more data
- Tools, which the model calls itself, while resources and prompts come from host or user
- Prompts, which the model picks from the server's template list before writing each reply
- Roots, which the model opens to read any directory that the server is allowed to touch
<!-- YW5zOjE= -->
> Tools are model-controlled; resources are attached by the application (addressed by URI); prompts are user-invoked templates such as slash commands. Roots are a client feature that tells the server which directories it may touch, not something the model opens.
> Ref: rules/04_tool-use-mcp.md, Key concepts (MCP architecture); Aula/class-04 deck, primitives table; MCP specification

Q: A developer adds debug print statements that write to stdout inside a stdio MCP server. What happens?
- Nothing harmful, since the host shows stdout lines in its log panel and ignores them otherwise
- The model sees each debug line as a tool result, so it answers using the debug text as data
- The server is promoted to Streamable HTTP, since stdout output means it wants a network port
- The client reads those lines as protocol messages, so the connection breaks; log to stderr
<!-- YW5zOjM= -->
> In the stdio transport the host speaks JSON-RPC over the server's stdin and stdout, so stdout must carry only protocol messages; anything else corrupts the stream. Logs go to stderr. "Works in the Inspector, hangs in the agent" usually means a stray print.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Running MCP servers in practice) and Self-check question 9; Aula/class-04 deck, "Pitfalls"

Q: What is the key security difference between MCP's two standard transports?
- Stdio needs OAuth 2.1 for every call, while Streamable HTTP trusts any client on the network
- Stdio runs locally with the user's privileges, while Streamable HTTP is remote and needs auth
- Stdio encrypts every message on disk, while Streamable HTTP sends all of its traffic in clear
- Stdio is sandboxed by the host by default, while Streamable HTTP can reach the user's files
<!-- YW5zOjE= -->
> A stdio server is a local subprocess: no network surface, but it inherits the user's privileges and takes credentials from the environment. Streamable HTTP is remote, so it needs authorization (OAuth 2.1 in the spec), Origin validation and least privilege. Stdio is not sandboxed by default: it is code you run with your privileges.
> Ref: rules/04_tool-use-mcp.md, Key concepts (MCP architecture; Security preview); Aula/class-04 deck, transports and authorization frame

Q: A remote MCP server receives a client's OAuth token and must call an upstream API. What does the rule of no token passthrough require?
- Use the server's own credentials upstream and reject any token not issued for this server
- Forward the client's token upstream unchanged, so the API sees the real user's identity
- Store the client's token in .mcp.json, so every later call can reuse it without a login
- Copy the client's token into the tool description, so the model can pass it when needed
<!-- YW5zOjA= -->
> The MCP server is a resource server: clients request tokens for that specific server, the server must reject tokens not issued for it, and it never forwards the client's token to an upstream API; it uses its own credentials there. Forwarding is the tempting shortcut, and it is exactly what the rule forbids.
> Ref: rules/04_tool-use-mcp.md, Key concepts (MCP architecture); Aula/class-04 deck, authorization frame; MCP specification

## mcp-practice

Q: Your whole team needs the same MCP server for a repository, and it requires an API token. How should it be configured in Claude Code?
- User scope in each home folder, with the token typed into every developer's config file
- Local scope only, with the token pasted into the repository's README for the team to copy
- Project scope written to a committed .mcp.json, with the token read from an env variable
- Project scope written to a committed .mcp.json, with the token stored inline in that file
<!-- YW5zOjI= -->
> Project scope writes `.mcp.json` at the repo root, committed so the team shares it, and each user approves it on first use. Secrets go in environment variables, never in `.mcp.json`; the inline-token option gets the scope right but commits the secret.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Running MCP servers in practice: scopes) and Self-check question 8; Aula/class-04 deck, scopes table

Q: How does the "code execution with MCP" approach reduce the context a large toolset consumes?
- It compresses every tool description into a short hash that the model expands on demand
- It merges all connected servers into one tool, so only one definition sits in the prompt
- It caches every tool result on disk, so the model never has to read any tool output again
- It loads tool definitions only when needed and keeps large intermediate data out of context
<!-- YW5zOjM= -->
> Presenting tools as code APIs on a filesystem lets the agent discover them on demand and call them from code, so definitions load only when needed and big intermediate results are filtered in the execution environment instead of passing through the context. It is progressive disclosure applied to tools.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Token economics); Anthropic, *Code execution with MCP*

Q: The gap is your team's release procedure: a checklist, its conventions and two helper scripts. Which way of shipping it to an agent fits best?
- A skill, since the gap is know-how and only its name and description load up front
- An MCP server, since typed tools with OAuth are required for any written procedure
- A CLI via bash, since a procedure is best kept in the help text of a new command
- A longer system prompt, since every rule should sit in context on every request
<!-- YW5zOjA= -->
> Rule of thumb: access means MCP or a CLI; procedure means a skill. A skill is a folder with `SKILL.md` instructions and scripts, loaded on demand, so it costs almost no standing context. An MCP server fits remote services and credentials the agent should not see, not know-how.
> Ref: rules/04_tool-use-mcp.md, Key concepts (MCP vs CLI vs skill); Aula/class-04 deck, MCP vs CLI vs skill table
