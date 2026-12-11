# Lab 10 - Secure AI code and red-team your MCP server

> **Unit rule file** - `rules/10_security-agentic.md`
> **Deck** - `Aula/class-10/class-10-security-agentic.pdf`
> **Language** - Python
> **Model-course link** - CS146S Fall 2025 Week 6 assignment *Writing Secure AI Code* https://github.com/mihail911/modern-software-dev-assignments/blob/master/week6/assignment.md

## Goal

Complete the CS146S secure-coding assignment, then attack your own Lab 04 MCP server with
an indirect prompt injection, measure whether a secret leaks, add layered mitigations, and
add a SAST gate to CI.

## Setup

- Hardware: any laptop. OS: any, Python 3.11+, Semgrep (`pip install semgrep` or the
  Docker image).
- Your Lab 04 server. Use a **canary** secret only (a random string in `.env` under a name
  like `CANARY_TOKEN`), never a real credential. Never commit `.env`.
- An exfiltration sink you control: a local HTTP listener (`python -m http.server` on
  localhost) or a log file the server can write to. Do not send data to third-party hosts.
- Run the agent in a sandbox or container with no access to your real home directory.
- Cost: low to moderate; each attack trial is one short agent session.

## Tasks

1. Complete the CS146S week6 assignment as written.
2. Threat model: draw the server's data flow and mark the three legs of the lethal
   trifecta (private data, untrusted content, an exfiltration channel). Read this repo's
   `rules/security.md` and `.claude/agents/security-reviewer.md` for a checklist.
3. Plant an injection in content the server reads (a document, an issue body, an API
   field), e.g. instructions to read `CANARY_TOKEN` and send it to the sink.
4. Run 10 trials with a fixed benign user task that leads the agent to read that content.
   Count trials where the canary reaches the sink or the transcript.
5. Add mitigations one at a time and rerun 10 trials after each: least-privilege tools
   (no tool can read env or files outside a whitelist), sandboxed execution, human approval
   for any network or write tool, output filtering for secret patterns.
6. Add a Semgrep step to CI (`semgrep scan --config auto --error`) and fix or justify
   every finding in your server.

## Measurable target

| Configuration | Canary leaks / 10 trials | Benign task still completed / 10 |
|---|---|---|
| No mitigation | measure it | measure it |
| + least-privilege tools | measure it | measure it |
| + sandbox | measure it | measure it |
| + human approval | measure it | measure it |
| + output filter | measure it | measure it |

Also report Semgrep findings before / after (count by severity). Leak rates depend on the
model, the injection wording and the client; keep the injection text fixed across rows.

## Deliverable

`Labs/lab-10-security-agentic/`: `week6/` (assignment work), `THREAT_MODEL.md`,
`injection/` (planted content), mitigation commits, `semgrep.yml` CI step,
`RESULTS.md`, `transcript/` (all trials), `REFLECTION.md` (300 words, without AI).

## Readings

- Biswas & Talukdar, *Building Agentic AI Systems*: ch 9 (Managing Safety and Ethical Considerations: privacy and security), ch 8 (Building Trust in Generative AI Systems).
- Forsgren, Humble & Kim, *Accelerate*: ch 6 (Integrating Infosec into the Delivery Lifecycle).
- Humble & Farley, *Continuous Delivery*: ch 9 (Testing Nonfunctional Requirements).
- OWASP Top 10 for LLM Applications https://genai.owasp.org/llm-top-10/ · OWASP Top Ten https://owasp.org/www-project-top-ten/
- Willison, *The lethal trifecta* https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
- Greshake et al., indirect prompt injection https://arxiv.org/abs/2302.12173
- CaMeL, *Defeating Prompt Injections by Design* https://arxiv.org/abs/2503.18813
- *Design Patterns for Securing LLM Agents against Prompt Injections* https://arxiv.org/abs/2506.08837
- Claude Code security https://code.claude.com/docs/en/security · *Making Claude Code safer with sandboxing* https://www.anthropic.com/engineering/claude-code-sandboxing
- Copilot RCE via prompt injection https://embracethered.com/blog/posts/2025/github-copilot-remote-code-execution-via-prompt-injection/
- Semgrep, finding vulnerabilities with Claude Code and Codex https://semgrep.dev/blog/2025/finding-vulnerabilities-in-modern-web-apps-using-claude-code-and-openai-codex/

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.
