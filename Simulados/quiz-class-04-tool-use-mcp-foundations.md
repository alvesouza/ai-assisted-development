---
quiz: "Class 04 — Tool Use and the Model Context Protocol: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: A tool definition (name, description, JSON Schema for the input) works as a contract between the model and the host. Which description of that contract is correct?
- The model runs the call inside the provider's servers and returns the output, while the schema only documents the arguments for humans
- The server sends its definitions once at the start of a session, after which they cost nothing and the model can call any of them
- The schema is a hint the host ignores: it passes any arguments through and lets the remote API decide what to accept or reject
- The model emits a call that must fit the input schema; the host checks and runs it and returns a result or an actionable error
<!-- YW5zOjM= -->
> The model only *requests*; the host executes, which makes the host the security boundary. The schema fixes what a valid call is, the description says when to use the tool, and the output and error shapes say what comes back, including errors the model can act on. Definitions are part of the prompt prefix and are paid for on every turn.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool calling); Aula/class-04 deck, "Definition 1: a tool as a typed contract" and "The tool-call lifecycle inside the host"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (tools); Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 8 Conversational Agency ("Guidelines for Tool Definitions")

Q: When is a toolset for an agent "done" in the course's sense?
- When each tool returns the right output when called by hand in the MCP Inspector with valid arguments
- When the toolset mirrors every endpoint of the API, so no task the API supports is left without a tool
- When the agent picks and uses the tools correctly on a set of realistic tasks, at a token cost you measured
- When every tool description is as short as possible, since fewer tokens per definition is the goal itself
<!-- YW5zOjI= -->
> The acceptance criterion is behavioural: task success on a task set, with the token cost of definitions and outputs measured. "Works when I call it" is a listed pitfall, since the model must also *select* and *use* the tool. A 1:1 API mirror and minimal descriptions both hurt selection.
> Ref: rules/04_tool-use-mcp.md, Common pitfalls; Aula/class-04 deck, "What to measure about a toolset" and "Lab brief"

## formal-setup

Q: MCP servers offer three primitives. Which pairing with who controls each one is correct?
- Tools by the model, resources by the application, prompts by the user
- Tools by the user, resources by the model, prompts by the application
- Tools by the application, resources by the user, prompts by the model
- Tools, resources and prompts all by the model, which picks among them
<!-- YW5zOjA= -->
> Only tools are invoked by the model on its own. Resources (data addressed by URI, such as `issues://412`) are attached by the host application, and prompts are user-invoked templates such as a slash command. Client-side features run the other way: sampling lets the server ask the host's model, elicitation lets it ask the user.
> Ref: rules/04_tool-use-mcp.md, Key concepts (MCP architecture); Aula/class-04 deck, "Definition 6: MCP primitives and who controls them"

Q: Which message order matches the MCP lifecycle over JSON-RPC 2.0, up to the first tool call?
- `tools/call` first (to test the link), then `initialize` (capabilities), then `tools/list`, then `notifications/initialized`
- `tools/list` request and reply (definitions), then `initialize`, then `tools/call`, then `notifications/initialized`
- `notifications/initialized` (no reply), then `tools/call`, then `initialize` and `tools/list` only if the call fails
- `initialize` request and reply (capabilities), then `notifications/initialized`, then `tools/list`, then `tools/call`
<!-- YW5zOjM= -->
> The lifecycle is initialize (capability negotiation: the client and server each say what they support) → the client's `initialized` notification → operation (discovery via `tools/list`, then `tools/call`) → shutdown. Discovery is dynamic, and servers can announce `list_changed`. Calling before negotiation skips the contract both sides agreed to.
> Ref: rules/04_tool-use-mcp.md, Key concepts (MCP architecture); Aula/class-04 deck, "Definition 7: transports and the session lifecycle" and "An MCP session over stdio, message by message"

## conditions

Q: An MCP weather tool accepts `days` from 1 to 7, and the model calls it with `days = 9`. Which response is correct?
- A JSON-RPC `error` object with code -32602 and no text, since bad arguments are a protocol failure for the client
- An HTTP 400 Bad Request with an empty body, since the status code alone tells the model which field was wrong
- A result with `isError: true` and the text "days must be 1-7, got 9; retry with a value in range"
- A result with `isError: false` and an empty forecast, so the model sees the call succeed and moves on to the next step
<!-- YW5zOjI= -->
> Tool failures are *results* with `isError: true`, which the model sees and can act on; JSON-RPC `error` objects are for protocol failures and reach the client, not the model. An actionable error names the field, the rule and the value received. A bare 400 or a silent empty result leaves the model guessing.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool design principles: actionable errors); Aula/class-04 deck, "Tool errors vs protocol errors" and "Worked example 3: (b), (c), answer and interpretation"; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 8 Conversational Agency ("Guidelines for Tool Definitions": dealing with tool errors)

Q: A remote MCP server on Streamable HTTP calls an upstream API for its users. Which behaviour meets the MCP authorization conditions?
- Accept only tokens issued for this server (its resource indicator) and call the upstream API with the server's own credentials
- Accept any valid token from the authorization server (whatever its audience) and forward it upstream so the user's rights apply
- Accept tokens only over stdio (the safe transport), and on HTTP trust the `Origin` header alone as proof of who the caller is
- Accept the client's token and store it (in a server-side cache) for later sessions, so users need not repeat the OAuth flow
<!-- YW5zOjA= -->
> MCP authorization is based on OAuth 2.1: the server is a resource server, clients request tokens for that specific server, and the server must reject tokens not issued for it. No token passthrough: the server uses its own credentials upstream. Validating `Origin` is a transport hygiene rule, not authorization.
> Ref: rules/04_tool-use-mcp.md, Key concepts (MCP architecture; Security preview); Aula/class-04 deck, "Transports and authorization"

## assumptions

Q: A team chooses the stdio transport for a local MCP server. What does that choice buy, and what does it cost?
- A network-isolated sandbox around the server, at the cost of needing OAuth 2.1 for every local call it makes
- No network surface and no OAuth flow to build, at the cost of running with the user's full local privileges
- Shared use by the whole team over the network, at the cost of logging every message to stdout for debugging
- Read-only access to the user's files by default, at the cost of losing environment variables such as API tokens
<!-- YW5zOjE= -->
> stdio means the host launches the server as a subprocess and talks over stdin/stdout: no listening port, credentials from the environment. The flip side is that the server is code you run with your own privileges, so a third-party server needs review, pinned versions and least privilege. Stdout is the protocol channel; logs go to stderr.
> Ref: rules/04_tool-use-mcp.md, Key concepts (MCP architecture; Running MCP servers in practice); Aula/class-04 deck, "Transports and authorization" and "Worked example 3: (b), (c), answer and interpretation"

Q: A developer wraps each of an API's 40 REST endpoints as its own tool, assuming that what suits programs suits agents. What breaks?
- Forty definitions are paid on every turn and the model must chain low-level calls, so selection worsens and cost rises
- Nothing breaks, since the model already knows REST conventions and picks among endpoints as well as among task tools
- Only latency suffers, since definitions are sent once per session and selection accuracy does not depend on their count
- Only auth breaks, since each endpoint needs its own token, while selection and context cost match those of task tools
<!-- YW5zOjA= -->
> An API is designed for programs that know what they want; an agent needs a few task-shaped tools (`schedule_meeting` rather than `list_users` + `list_events` + `create_event`), namespaced and with meaningful outputs. Definitions are standing context on every request, and more near-duplicate tools mean more selection errors.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool design principles) and Common pitfalls; Aula/class-04 deck, "An API wrapper vs an agent tool" and "Worked example 1: steps (a) and (b)"

## formal-results

Q: Let $D$ be the token size of a toolset's definitions and $N$ the number of model calls in a session. Which statement about their cost is correct?
- Definitions are sent once, at `initialize`, so they cost $D$ tokens per session whatever $N$ is; $D$ is read from the server's manifest
- Definitions cost tokens only when a tool is called, so the cost is $D$ times the number of calls made; tools never called are free of charge
- Definitions are output generated by the model, so they cost $N\cdot D$ (at the output price); $D$ is read from each response's usage field
- Definitions are input on every call, so about $N\cdot D$ input tokens (less on a cached prefix); $D$ is `count_tokens` with vs without `tools`
<!-- YW5zOjM= -->
> Tool definitions sit in the prompt prefix before the first user message and are re-sent with every request, so the tax scales with $N$; prompt caching lowers the price of a stable prefix but not its presence (and changing the tool list invalidates the cache). The course measures $D$ by counting tokens with and without the `tools` array.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Token economics) and Code patterns; Aula/class-04 deck, "Proposition 3: the standing cost of a toolset" and "Proposition 3: proof and corollaries"

Q: Which statement of the claim behind *code execution with MCP* is correct and complete?
- Presenting tools as code removes the need for a sandbox, since code the agent writes against a typed API cannot do harm
- Presenting tools as code APIs found on demand cuts context: definitions load when needed and big results stay in the sandbox
- Presenting tools as code makes outputs larger but cheaper, since results in code are billed at a lower price per token
- Presenting tools as code means the model never reads any description, since function names alone are enough to pick a tool
<!-- YW5zOjE= -->
> The claim has two mechanisms: definitions are discovered on demand (progressive disclosure) instead of standing in context, and intermediate data is filtered in code inside the execution environment instead of passing through the context. It presupposes a sandbox to run that code; it does not change prices or remove the need for descriptions.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Token economics); Aula/class-04 deck, "The context cost of tools: how to reduce it"; Anthropic, *Code execution with MCP*

## empirics

Q: Lab 04 redesigns a toolset to halve its tokens (definitions plus outputs) and compares task success out of 10 before and after. Which reading of the result is sound?
- The redesign is a win whenever tokens halve, since task success depends on the model and not on how the tools are defined
- The redesign is a win if each tool still works when called by hand, since manual calls show that the tools remain correct
- The redesign is a win only if success holds on the same 10 tasks; a token cut that loses tasks moved cost into failures
- The redesign is a win if success rises on a new and easier task set, since fresh tasks avoid tuning tools to the old ones
<!-- YW5zOjI= -->
> The experiment holds the task set fixed and changes the toolset, so tokens and success before vs after are comparable. The target is a joint condition: fewer tokens *and* no loss of success. Changing the task set (easier, new) breaks the comparison; manual calls do not test selection. Read the tasks that flipped, not only the totals: on 10 tasks a Wilson interval is wide, so the lab shows direction, not proof.
> Ref: rules/04_tool-use-mcp.md, Learning goal 4; Aula/class-04 deck, "A tool evaluation, designed like an experiment" and "Lab brief"

Q: You rewrite a tool's description. How should the course have you evaluate the change?
- Call the tool by hand in the MCP Inspector before and after, and keep the change if both calls return the same output
- Run a fixed set of realistic tasks through the agent before and after, scoring success, tool choice and tokens used
- Ask the model to rate the clarity of each description from 1 to 10, and keep the change if the mean rating goes up
- Count the words in the description before and after, and keep the change whenever the new version has fewer words
<!-- YW5zOjE= -->
> Descriptions are onboarding docs for the model, and they are evaluated like code: on a task set, measuring whether the agent picks the right tool, uses it correctly and at what token cost (Unit 11 formalizes this). A manual call never exercises selection; a self-rating is not an outcome; fewer words can cost accuracy.
> Ref: rules/04_tool-use-mcp.md, Key concepts (Tool design principles: descriptions as onboarding docs) and Common pitfalls; Aula/class-04 deck, "Tool design for agents" and "Threats to validity"; Huyen, *AI Engineering* (2025), Ch. 4 Evaluate AI Systems (evaluation pipeline)
