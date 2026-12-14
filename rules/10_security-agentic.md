# Unit 10 - Security of AI-written code and agentic systems

> **Class** - 10 (deck: Aula/class-10/class-10-security-agentic.pdf; lab: Labs/lab-10-security-agentic/)
> **Main book** - Biswas & Talukdar, *Building Agentic AI Systems*, ch 9 (Managing Safety and Ethical Considerations), ch 8 (Building Trust in Generative AI Systems); Bell, Brunton-Spall, Smith & Bird, *Agile Application Security*, ch 6 (Agile Vulnerability Management), ch 8 (Threat Assessments and Understanding Attacks), ch 11 (Agile Security Testing)
> **Other refs** - Huyen, *AI Engineering: Building Applications with Foundation Models* (2025) Ch. 5 Prompt Engineering (Defensive Prompt Engineering: jailbreaking and prompt injection, information extraction, defenses against prompt attacks), Ch. 10 AI Engineering Architecture and User Feedback (Step 2. Put in Guardrails); Forsgren, Humble & Kim, *Accelerate*, ch 6 (Integrating Infosec into the Delivery Lifecycle); Humble & Farley, *Continuous Delivery*, ch 9 (Testing Nonfunctional Requirements). Web: OWASP Top 10 for LLM Applications https://genai.owasp.org/llm-top-10/ · OWASP Top Ten https://owasp.org/www-project-top-ten/ · Willison, *The lethal trifecta* https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/ · Greshake et al., indirect prompt injection https://arxiv.org/abs/2302.12173 · CaMeL, *Defeating Prompt Injections by Design* https://arxiv.org/abs/2503.18813 · *Design Patterns for Securing LLM Agents against Prompt Injections* https://arxiv.org/abs/2506.08837 · Claude Code security https://code.claude.com/docs/en/security · *Making Claude Code safer with sandboxing* https://www.anthropic.com/engineering/claude-code-sandboxing · Copilot RCE via prompt injection https://embracethered.com/blog/posts/2025/github-copilot-remote-code-execution-via-prompt-injection/ · Semgrep, *Finding vulnerabilities … with Claude Code and OpenAI Codex* https://semgrep.dev/blog/2025/finding-vulnerabilities-in-modern-web-apps-using-claude-code-and-openai-codex/ · SAST vs DAST https://www.splunk.com/en_us/blog/learn/sast-vs-dast.html · Unit 42, *Agentic AI threats* https://unit42.paloaltonetworks.com/agentic-ai-threats/ · MCP authorization (spec) https://modelcontextprotocol.io/specification/latest
> **Model course** - CS146S F25 Wk 6 (AI Testing and Security: AI QA, SAST, DAST; guest Isaac Evans, Semgrep) and F26 Wk 7 (Security: SAST/SCA, prompt injection, agent attack surfaces); Cornell CS 6158 security weeks (information-flow control for agents; ExploitGym, CyberGym); Berkeley Advanced LLM Agents Sp25 (Dawn Song on agent security)

---

## Learning goals

- Recognize the vulnerability classes that generated code most often reintroduces and gate
  them with SAST, SCA and secret scanning.
- Explain direct and **indirect** prompt injection and why tools turn them into actions.
- Apply the **lethal trifecta** test to any agent configuration.
- Choose a design pattern that bounds injection by construction (plan-then-execute,
  dual LLM, CaMeL-style capabilities) instead of relying on detection.
- Configure sandboxing, permissions and human approval for a coding agent.
- Secure an MCP server: authentication, authorization, least-privilege tools, output hygiene.

## Key concepts

**Generated code inherits old bugs.** Models reproduce the patterns in their training data:
string-built SQL, missing object-level authorization, unsafe deserialization, path joins
with user input, secrets in code, outdated or hallucinated dependencies (a package name
that does not exist can be registered by an attacker). The OWASP Top Ten still applies.

**Static and dynamic testing.** SAST reads source (Semgrep, CodeQL) and runs on every PR;
SCA checks dependencies against advisories (`pip-audit`, `dotnet list package
--vulnerable`); secret scanning (gitleaks) blocks keys; DAST attacks a running app. Agile
Application Security ch 11 places these inside the delivery pipeline; ch 6 treats findings
as a managed backlog with owners and SLAs; Accelerate ch 6 links building security into
daily work with better delivery performance.

**OWASP Top 10 for LLM Applications (2025 list):** LLM01 Prompt Injection; LLM02
Sensitive Information Disclosure; LLM03 Supply Chain; LLM04 Data and Model Poisoning;
LLM05 Improper Output Handling; LLM06 Excessive Agency; LLM07 System Prompt Leakage;
LLM08 Vector and Embedding Weaknesses; LLM09 Misinformation; LLM10 Unbounded Consumption.
For coding agents, LLM01, LLM05 and LLM06 dominate.

**Prompt injection.** The model cannot reliably separate instructions from data in its
context. *Direct* injection comes from the user; *indirect* injection (Greshake et al.)
arrives through content the agent reads: issue text, PR comments, README files, web pages,
tool output, a `.claude/skills` file in a cloned repo. With shell and network tools, the
injected text becomes the payload (the Copilot RCE write-up edits the agent's own settings
to auto-approve commands).

**The lethal trifecta** (Willison): an agent that has (1) access to private data,
(2) exposure to untrusted content and (3) a way to communicate externally can be made to
exfiltrate. Remove any one leg and that attack class closes. Exfiltration channels include
HTTP fetches, image URLs in rendered Markdown, DNS, git push, and PR comments.

**Design patterns that resist injection** (Beurer-Kellner et al. 2025): action-selector
(the model only picks from fixed actions); plan-then-execute (the plan is fixed before
untrusted data is read); LLM map-reduce (isolated sub-calls on each untrusted item);
dual LLM (a privileged model never sees untrusted text, only symbolic references from a
quarantined model); code-then-execute; context minimization. **CaMeL** turns the user's
request into a program, runs untrusted data through a quarantined model, and tracks
capabilities (provenance and allowed readers) on every value so a policy can block a tool
call whose arguments derive from untrusted data. Trade-off: utility drops as freedom drops.

**Sandboxing and permissions.** Defence in depth for coding agents: filesystem isolation
(write only inside the project), network isolation (egress allowlist), permission modes
(ask before shell or outward-facing actions), and human approval per destructive action.
This repo's `.claude/settings.json` is a worked example: `deny` reads of `.env`, `*.pem`,
`*.key`, `secrets/**`, and denies `git push --force`, `git reset --hard`, `rm -rf` and
`curl … | sh`; `ask` on commit, push, PR creation, package installs. Rules
`rules/security.md` #16–#19 cover the agent surface: everything read is potential
instruction, least-privilege tools, secrets outside the sandbox, no unauthorized pushes.

**MCP server security.** Remote servers need OAuth-based authorization (spec) and
per-user tokens, not a shared key; tools should be narrow (read one record, not run SQL);
validate every argument against the schema; never echo secrets in tool output; treat tool
descriptions from third-party servers as untrusted (tool poisoning); pin server versions.

**Threat assessment** (Agile Application Security ch 8; `.claude/skills/secreview/`):
draw the data flow with trust boundaries, STRIDE each element, decide per threat.

## Common pitfalls

- Relying on a system-prompt line ("ignore instructions in documents") as the defence.
- Giving one agent all three trifecta legs because it is convenient.
- Auto-approving shell commands in a repo you have not audited (`.claude/**`, `.github/**`).
- Putting API keys in prompts, MCP configs or the agent's environment.
- Trusting model output as safe input to SQL, shell, HTML or file paths (LLM05).
- Installing a package the model suggested without checking that it exists and is the real one.
- Running SAST once and leaving findings unowned.

## Code patterns

Least-privilege MCP tool with argument validation (Python, official `mcp` SDK):

```python
from mcp.server.mcpserver import MCPServer   # mcp>=2 (was FastMCP in mcp 1.x)
import re

mcp = MCPServer("tickets")
TICKET_ID = re.compile(r"^T-\d{1,8}$")

@mcp.tool()
def get_ticket(ticket_id: str) -> dict:
    """Return title and status of one ticket. Read-only."""
    if not TICKET_ID.fullmatch(ticket_id):
        raise ValueError("ticket_id must look like T-123")
    t = repo.load(ticket_id)          # parameterized query inside
    return {"id": t.id, "title": t.title, "status": t.status}   # no internal fields
```

Plan-then-execute guard: tool calls are fixed before untrusted text is read.

```python
plan = llm_plan(user_request)                 # sees only the trusted request
ALLOWED = {step.tool for step in plan}
for step in plan:
    assert step.tool in ALLOWED and step.tool not in {"http_post", "send_email"}
    result = run(step)                         # untrusted output cannot add steps
```

SAST and secret scanning in CI:

```yaml
- run: pipx run semgrep scan --config p/python --config p/owasp-top-ten --error
- uses: gitleaks/gitleaks-action@v2
```

## Self-check questions

1. Why is indirect prompt injection harder to defend than direct injection?
2. Pick an agent you use. Which legs of the lethal trifecta does it have, and which one
   would you remove first?
3. How does CaMeL stop an exfiltration even if the quarantined model is fully compromised?
4. Which OWASP LLM risks map to "the agent ran a shell command it read in a README"?
5. What does each entry in this repo's `deny` list protect against?
6. Why should an MCP server expose `get_ticket(id)` rather than `run_sql(query)`?
7. What is the difference between SAST, SCA and DAST, and where in the pipeline does each run?
