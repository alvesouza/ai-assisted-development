---
quiz: "Class 04 — Tool Use and the Model Context Protocol: concepts"
tags:
  foundations: "Foundations: valid vs acceptable calls, safe retries, untrusted output"
  tool-design: "Designing tools for agents"
  mcp-practice: "Running, scoping and choosing MCP servers"
---

## foundations

Q: A tool has input JSON Schema $S$. Let $V(S)$ be the set of argument objects that validate against $S$, and $A_T(\sigma)$ the inputs the tool can carry out meaningfully in world state $\sigma$ (the issue exists, the user may edit it). The model calls `get_issue` with `{"number": 99999}`, and the input validates. What has validation established?
- Only $x\in V(S)$: a validator sees $x$ and $S$, not $\sigma$, so the tool must check the world and say what is wrong
- That $x\in A_T(\sigma)$, since a schema with types and required keys already encodes every condition the tool depends on
- Nothing at all, since validation runs after the tool executes and only records whether the call raised an exception
- That $x\in A_T(\sigma)$ whenever the tool is declared strict, since strict mode makes the provider check the world state
<!-- YW5zOjA= -->
> A validator is a function of $x$ and $S$ only, so it decides membership in $V(S)$ and nothing that depends on $\sigma$: existence, authorization, relations between fields. Push what you can into $S$ (enums, bounds, `additionalProperties: false`), then validate again in the implementation against the world. Strict mode guarantees that every emitted input is in $V(S)$; by the same argument it may still lie outside $A_T(\sigma)$. Validation happens before execution, which is why an invalid call can be rejected without running the tool.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool calling); Aula/class-04 deck, "Definition 2: valid calls and acceptable calls", "Proposition 1: a schema guarantees shape, not semantics" and "Proposition 2: what strict tools buy"

Q: A tool call $x$ maps world state $\sigma$ to $h_x(\sigma)$. A host that loses a reply cannot tell whether the attempt executed, so it retries, and with no other writer in between $h_x$ runs $k\ge1$ times. Under which condition is the final state the same as after one execution, and which tool meets it?
- When $h_x$ is read-only, since any call that writes leaves $k$ copies of its effect after $k$ runs, as `set_labels` does
- When the host waits long enough between attempts, since a delay lets the first run finish; `create_issue` then meets it
- When $h_x(h_x(\sigma))=h_x(\sigma)$ for every $\sigma$, by induction on $k$; `set_labels` meets it, `create_issue` does not
- When $k$ stays within the retry cap $R_{\max}$, since a bounded number of runs cannot duplicate effects; any tool meets it
<!-- YW5zOjI= -->
> Idempotency gives the result by induction: after one run the state is $h_x(\sigma)$, and each further run maps $h_x(\sigma)$ to itself. Read-only tools are the special case $h_x=\mathrm{id}$, but set-style writes (`set_labels`) qualify too; `create_issue` creates $k$ issues in $k$ runs, whatever the delay or the cap. To make a call idempotent, add an idempotency key the server stores, prefer set-style operations to deltas, and mark the tool with `idempotentHint`.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool design principles); Aula/class-04 deck, "Definition 4: effects, idempotency, annotations", "Proposition 4: idempotent tools make retries safe" and "Proposition 4 in numbers, and how to make a call idempotent"

Q: A tool result $o_t$ contains text that a third party can choose (an issue body, a web page). The host appends it to the context, $C_{t+1}=C_t\Vert a_t\Vert o_t$, and the model's next action is drawn from $\pi(\cdot\mid C_{t+1})$ with no channel that marks tokens as data rather than instructions. What follows?
- The third party cannot affect $a_{t+1}$, since tool results enter the context in a separate role the model never obeys
- The third party can influence $a_{t+1}$, and only controls outside $\pi$ (permissions, least privilege, approval) bound it
- The third party can influence $a_{t+1}$, but a firm system prompt telling the model to ignore tool text removes that risk
- The third party can influence $a_{t+1}$ only for a remote server, since stdio results come from the user's own machine
<!-- YW5zOjE= -->
> The chosen text is part of $C_{t+1}$ and $a_{t+1}$ is a function of all of it, so no property of the model alone excludes its influence; an instruction in the system prompt is more text in the same channel. The host's gate acts on the action after it is emitted and does not depend on the context, so it holds whatever the text said. A local stdio server still reads third-party text (issues, files, pages), and tool *descriptions* carry the same risk ("tool poisoning").
> Ref: rules/04_tool-use-mcp.md, Key concepts (Security preview); Aula/class-04 deck, "Proposition 5: tool output is untrusted input" and "Trust boundaries"; Huyen, *AI Engineering* (2025), Ch. 5 Prompt Engineering (defensive prompt engineering: prompt injection)

## tool-design

Q: An agent calls a create_issue tool with a bad labels argument. Which error text best lets it recover on the next call?
- "400 Bad Request", passed through unchanged from the upstream API with its headers
- "Traceback: KeyError in handler.py line 88", the full stack trace from the server
- "Invalid input. Check your arguments and then try the call again with valid values"
- "labels must be a list of existing label names, e.g. ['bug']; got 'bug,urgent'"
<!-- YW5zOjM= -->
> Errors that teach name the field, what was received, what is valid (with an example) and the next action, so the model can fix the call. "400 Bad Request" with no field name or example is a listed pitfall, and a stack trace tells the model where the server broke, not what to send instead. In the `mcp` 2.x SDK a plain exception reaches the model as "Error executing tool ..." with the message hidden; raise `ToolError` for failures the model should read.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool design principles: actionable errors) and Common pitfalls; Aula/class-04 deck, "Errors that tell the model what to do next" and "In-class exercise 1 (L04 Q4): errors an agent can recover from"; Anthropic, *Writing effective tools for agents*

Q: An MCP server sits in front of a vendor API and adds authentication, rate limiting and audit logging. Which Gang-of-Four pattern names that role?
- Proxy, which controls access to the real object through auth, limits and audit records
- Adapter, which converts the API's interface into the tool schema that the agent expects
- Facade, which gives one simple entry point over a subsystem of several related services
- Command, which turns each request into an object that can be logged, queued or replayed
<!-- YW5zOjA= -->
> A Proxy stands in front of the real object, with the same operations, and controls access to it: auth, rate limits, redaction, audit logs. Adapter is the closest distractor, but it converts an incompatible interface rather than guarding access; a tool that runs build, push and DNS update behind one call is a Facade; the tool call itself is the Command.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Design-pattern view); Aula/class-04 deck, "Design patterns: tools are adapters" and "In-class exercise 2 (L04 Q7): name the GoF pattern"; Gamma, Helm, Johnson & Vlissides, *Design Patterns* ch 4 Structural Patterns (Adapter, Facade, Proxy), ch 5 Behavioral Patterns (Command)

Q: A third-party MCP server marks its `sync_repo` tool with the annotation `readOnlyHint: true`. What does that annotation guarantee to the host?
- That the call cannot change any state, since the MCP client blocks any write a read-only tool attempts at run time
- That the host may run it without approval, since the protocol makes a read-only hint binding on every conforming server
- Nothing enforced: it is a hint written by the server's author, and the host's own permissions still decide what runs
- That the server runs in a sandbox, since the protocol requires read-only tools to execute without filesystem access
<!-- YW5zOjI= -->
> Tool annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`) describe the tool's effects as its author claims them. From a server you do not trust, "read-only" is a claim, not a guarantee: nothing in the client inspects what the implementation does. The host's permissions and approvals decide, and destructive tools need an approval step whatever their annotations say.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Security preview) and Common pitfalls; Aula/class-04 deck, "Definition 4: effects, idempotency, annotations" and "Pitfalls (2/2), and three misconceptions"

## mcp-practice

Q: A developer adds debug print statements that write to stdout inside a stdio MCP server. What happens?
- Nothing harmful, since the host shows stdout lines in its log panel and ignores them otherwise
- The client reads those lines as protocol messages, so the connection breaks; log to stderr
- The model sees each debug line as a tool result, so it answers using the debug text as data
- The server is promoted to Streamable HTTP, since stdout output means it wants a network port
<!-- YW5zOjE= -->
> In the stdio transport the host speaks newline-delimited JSON-RPC over the server's stdin and stdout, so every stdout line must be a protocol message; anything else fails the parse or puts the client out of step. Logs go to stderr (`logging.basicConfig(stream=sys.stderr)`), and the same bug appears in C# with a console logger on stdout. "Works in the Inspector, hangs in the agent" usually means a stray print.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Running MCP servers in practice) and Self-check question 9; Aula/class-04 deck, "Worked example 5: mechanism, fix, interpretation" and "Pitfalls (1/2)"

Q: Your whole team needs the same MCP server for a repository, and it requires an API token. How should it be configured in Claude Code?
- User scope in each home folder, with the token typed into every developer's config file
- Local scope only, with the token pasted into the repository's README for the team to copy
- Project scope written to a committed .mcp.json, with the token stored inline in that file
- Project scope written to a committed .mcp.json, with the token read from an env variable
<!-- YW5zOjM= -->
> Project scope writes `.mcp.json` at the repo root, committed so the team shares it, and each user approves it on first use. Secrets go in environment variables (`-e KEY=value` at add time), never in `.mcp.json`; the inline-token option gets the scope right but commits the secret.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Running MCP servers in practice: scopes) and Self-check question 8; Aula/class-04 deck, "Definition 8: configuration scopes (Claude Code)" and "In-class exercise 3 (L04 Q10): MCP server, CLI or skill?"

Q: The gap is your team's release procedure: a checklist, its conventions and two helper scripts. Which way of shipping it to an agent fits best?
- A skill, since the gap is know-how and only its name and description load up front
- An MCP server, since typed tools with OAuth are required for any written procedure
- A CLI via bash, since a procedure is best kept in the help text of a new command
- A longer system prompt, since every rule should sit in context on every request
<!-- YW5zOjA= -->
> Rule of thumb: access means MCP or a CLI; procedure means a skill. A skill is a folder with `SKILL.md` instructions and scripts, loaded on demand, so it costs almost no standing context. An MCP server fits remote services, structured results and credentials the agent should not see, not know-how.
> Ref: rules/04_tool-use-mcp.md, Key concepts (MCP vs CLI vs skill); Aula/class-04 deck, "MCP server, CLI or skill?" and "In-class exercise 3 (L04 Q10): MCP server, CLI or skill?"

Q: A search tool returns at most `limit` hits per call. Which result shape follows the course's guidance when more hits exist than were returned?
- The first `limit` hits and nothing else, since any extra text in the result costs tokens that the task does not need
- Every hit at once, in detailed form, since a model that sees all the data never has to make a second call to the tool
- The hits, then a footer with the total, the range shown and the exact next call, such as `cursor="10"`, for the rest
- The hits plus a JSON-RPC error saying the list was cut, since a truncated list is a protocol failure the client handles
<!-- YW5zOjI= -->
> Silent truncation looks like "there is nothing more", so a page must say what it holds and how to get the rest; the footer costs a few tokens and saves a wrong conclusion. Returning everything in detailed form floods the context (the output is the next prompt). A cut list is not a protocol failure: JSON-RPC errors reach the client code, not the model.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool design principles); Aula/class-04 deck, "Pagination and truncation: shape the result" and "An API wrapper vs an agent tool"; Anthropic, *Writing effective tools for agents*
