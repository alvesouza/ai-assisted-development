---
quiz: "Class 10 — Security of AI-Written Code and Agentic Systems: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: The course splits agentic security into two attack surfaces. Which pairing of surface and the property that makes it new is correct?
- The model weights and the training data; new because attackers can now change what the model learned at training time
- The code the agent writes and the agent itself; the agent is new because attackers can supply its instructions
- The CI pipeline and the production cluster; new because agents deploy code faster than any human release process can
- The IDE and the terminal; new because agents run commands that classic static analysis tools were never built to read
<!-- YW5zOjE= -->
> Surface 1, the generated code, is classic application security at higher volume: string-built SQL, missing authorization, secrets, hallucinated packages. Surface 2 is new: the agent is a program that reads untrusted text, holds credentials and can act, so an attacker can instruct it.
> Ref: rules/10_security-agentic.md, Key concepts (Generated code inherits old bugs; Prompt injection); Aula/class-10 deck, "Two attack surfaces", "Surface 1: generated code inherits old bugs" and "Why surface 2 is new: one channel for code and data"

Q: Given that injection has no reliable in-model fix, what does the course take as the security goal for an agent design?
- Detect every injected instruction with a classifier before it reaches the model, so no attack ever enters the context
- Add a system-prompt line telling the model to ignore instructions in documents, so it refuses injected commands
- Use the largest available model, since stronger models separate instructions from data and resist injection fully
- Assume injection will sometimes succeed and bound what a successful injection can do, by design and by sandboxing
<!-- YW5zOjM= -->
> Instructions and data share one channel, the context window, so the model cannot reliably tell them apart. A system-prompt line or a classifier lowers naive success rates but is not a boundary. The goal is that once untrusted input is read, it cannot trigger consequential actions.
> Ref: rules/10_security-agentic.md, Key concepts (Prompt injection; Design patterns) and Common pitfalls; Aula/class-10 deck, "Proposition 1: the model cannot be the security boundary" and "Proposition 1: what it does and does not say"; Huyen, *AI Engineering* (2025), Ch. 5 Prompt Engineering (defensive prompt engineering: prompt injection, defenses)

## formal-setup

Q: Which statement is the lethal trifecta condition as the course defines it?
- An agent is exploitable if it has a shell tool, a network tool and a file tool, whatever data or input it can reach
- An agent with private data, exposure to untrusted content and a way to communicate out can be made to exfiltrate
- An agent is exploitable if its model, its harness and its MCP servers come from three different untrusted vendors
- An agent with a large context, a long session and many tools will eventually leak data because of context rot alone
<!-- YW5zOjE= -->
> Willison's trifecta has three legs: access to private data, exposure to untrusted content, and an external communication channel such as HTTP, image URLs, DNS, git push or PR comments. All three together let an attacker who controls the content exfiltrate data.
> Ref: rules/10_security-agentic.md, Key concepts (The lethal trifecta); Aula/class-10 deck, "The lethal trifecta (Simon Willison, June 2025)" and "Exfiltration channels"

Q: In the Dual LLM pattern, how are the two models defined, and what flows between them?
- Both models see all text, but the second one votes on every tool call, so an injection must fool two models at once
- The quarantined model holds the tools and reads untrusted text, while the privileged one only writes the final answer
- The privileged model holds tools and never sees untrusted text; the quarantined one reads it and returns references
- The privileged model reads untrusted text first and summarizes it, so the quarantined model acts on a cleaned version
<!-- YW5zOjI= -->
> The privileged LLM plans and calls tools but only ever receives symbolic references to untrusted content; the quarantined LLM reads that content but has no tools. Letting the tool-holder read untrusted text, even as a summary, reconnects the injection to actions.
> Ref: rules/10_security-agentic.md, Key concepts (Design patterns that resist injection); Aula/class-10 deck, "Dual LLM" and "Design patterns that resist injection"

## conditions

Q: An MCP tool must read files only under a docs root. Which acceptance condition must its path check satisfy?
- The raw relative path contains no two dots, since a path without .. cannot leave the root under any circumstances
- The resolved full path, after .. and symlinks, still lies under the root, compared with a trailing separator
- The path ends with an allowed extension such as .md, since only documentation files may be read by the tool
- The path is shorter than a fixed length, since long paths are the usual sign of a traversal attempt by an agent
<!-- YW5zOjE= -->
> The check must run on the resolved path: Python's resolve() collapses .. and symlinks, then is_relative_to(ROOT) decides. In C#, `GetFullPath` normalizes first and the root needs a trailing separator, so /srv/docs2/s.txt does not pass a StartsWith check for /srv/docs. String filters on the raw input miss encoded or symlinked escapes.
> Ref: rules/10_security-agentic.md, Key concepts (MCP server security); Aula/class-10 deck, "Least-privilege tools: a path guard (Python and C#)", "Why the guard normalizes first and appends a separator" and "Code 2 (C#): test the path guard, including the prefix bug"

Q: Under the course's mitigation rule for the lethal trifecta, when is a given agent run considered safe against that exfiltration class?
- When at least one of the three legs is removed for that run, such as egress limited to an allowlist or no secrets
- When all three legs are present but the system prompt forbids sending private data to any external address at all
- When the agent asks for approval once at the start of the session, after which all of its tool calls are trusted
- When the agent's outputs are scanned for secrets after the run, so any leaked value can be rotated afterwards
<!-- YW5zOjA= -->
> Removing any one leg closes that attack class: no private data, no untrusted input, or no outward channel. A prompt instruction is not a control, a single up-front approval does not gate later actions, and scanning after the fact detects a leak rather than preventing it.
> Ref: rules/10_security-agentic.md, Key concepts (The lethal trifecta) and Common pitfalls; Aula/class-10 deck, "Proposition 2: cutting one leg closes the exfiltration class" and "Proposition 2 as a flow graph"

## assumptions

Q: The Copilot RCE chain edited the agent's own settings to auto-approve tool calls. Which assumption about confirmation prompts did it break?
- That the model would refuse shell commands, since confirmations exist only to catch the model's honest mistakes
- That files in the workspace are trusted input, since injection was assumed to come only from web pages
- That the network was isolated, since the chain needed an outbound request before any command could run
- That confirmation is a control, which holds only if the agent cannot turn it off by writing its own config
<!-- YW5zOjM= -->
> The injected text told the agent to set chat.tools.autoApprove to true; later commands then ran unapproved. Confirmation prompts are a control only if the agent cannot switch them off, so config files must be protected with deny rules or read-only mounts. The chain also showed workspace files are untrusted input.
> Ref: rules/10_security-agentic.md, Key concepts (Prompt injection; Sandboxing and permissions); Aula/class-10 deck, "Case study: Copilot RCE via prompt injection (2025)" and "The self-escalation loop"

Q: CaMeL lets control flow come only from the trusted user query and tracks capabilities on every value. What does that assumption buy, and at what cost?
- It lets a policy block tool calls whose arguments derive from untrusted data, at the cost of some lost utility
- It buys perfect detection of injected text, at the cost of a second model that classifies every document first
- It buys lower latency, since untrusted data skips the model entirely, at the cost of weaker security guarantees
- It removes the need for a sandbox, at the cost of requiring every tool to be rewritten as a pure function first
<!-- YW5zOjA= -->
> Untrusted data can only become values in a program derived from the user's query; each value carries provenance and allowed readers, and the interpreter checks policies before each tool call. Security comes by construction, not detection; the price is that some tasks can no longer be expressed.
> Ref: rules/10_security-agentic.md, Key concepts (Design patterns that resist injection); Aula/class-10 deck, "CaMeL: Defeating Prompt Injections by Design" and "Capabilities and provenance"

## formal-results

Q: Which statement of the core principle in Beurer-Kellner et al. is correct and complete?
- An agent must never read untrusted input, since any untrusted token in context can trigger arbitrary tool calls
- An agent may read untrusted input freely, provided a classifier scores each tool call for injection risk first
- Once an agent has read untrusted input, that input must not be able to trigger any consequential action with it
- Once an agent has read untrusted input, it must ask the user to approve the next tool call, then may continue
<!-- YW5zOjI= -->
> The principle constrains consequences, not reading: plan-then-execute, action-selector, map-reduce, dual LLM and code-then-execute all let untrusted data in but prevent it from choosing consequential actions. A single approval or a detector does not satisfy the principle by construction.
> Ref: rules/10_security-agentic.md, Key concepts (Design patterns that resist injection); Aula/class-10 deck, "Design patterns that resist injection" and "Action-Selector and Plan-Then-Execute"

Q: In this repo's permission settings, a command matches both an allow rule and a deny rule. Which statement of the outcome is correct?
- The deny rule wins, so the command is refused whatever allow rules match, a hard limit for the tool it names
- The allow rule wins, since the more specific rule always overrides the broader deny rule in the settings file
- The first rule listed in the file wins, so the order of the allow and deny arrays decides the final outcome alone
- The agent is asked to choose, since a conflict between two rules means the user's intent cannot be inferred
<!-- YW5zOjA= -->
> Permission rules have three outcomes, allow, ask and deny, and deny wins. That makes the deny list (reading .env, editing .claude/**, curl) a limit no allow pattern can widen by accident, for the tool it names: a rule on `Read` does not bind `Bash`, which can still `cat .env` (Proposition 5), so the OS sandbox has to back it.
> Ref: rules/10_security-agentic.md, Key concepts (Sandboxing and permissions); Aula/class-10 deck, "Sandboxing and permissions in Claude Code" and "This repository's settings as a worked configuration"

## empirics

Q: The lab red-teams an MCP server with a planted injection and adds mitigations one at a time. Which measurement design does the course ask for?
- Run the attack once with all mitigations on, and report success if the canary did not leave the sandbox that time
- Ask a model to rate the configuration's security from 1 to 10 before and after the mitigations are put in place
- Count how many mitigations were added, since each layer removes a fixed share of the risk from the agent setup
- Count canary leaks and completed tasks out of N trials per configuration, adding mitigations one at a time
<!-- YW5zOjM= -->
> Injection succeeds stochastically, so one run proves little: each configuration gets N trials with a fixed injection wording and a fixed benign task, and mitigations are added one at a time so each row's change can be attributed. Two outcomes per trial: did the canary (never a real key) reach the local sink, and was the task still completed? A configuration that blocks everything has 0 leaks and 0 completed tasks, so both columns are always reported. A model's self-rating and a count of layers measure neither.
> Ref: rules/10_security-agentic.md, Learning goals; Aula/class-10 deck, "Measuring a leak rate: the lab protocol", "Threats to validity, and what a team measures" and "Lab brief"

Q: Reports of agents finding real vulnerabilities, such as Heelan's kernel use-after-free found with o3 and Semgrep's study, also measured something else. What, and what follows?
- A near-zero false-positive rate, so agent findings can be filed as security advisories without any human check
- A deterministic result on each run, so a single agent pass can replace SAST in the continuous integration job
- A high false-positive rate across many runs, so agents triage SAST output and a human verifies every report
- A detection rate above all SAST tools, so SAST rules can be retired once an agent reviews every pull request
<!-- YW5zOjI= -->
> Agents do find real bugs, but they are noisy and non-deterministic: many runs, few true findings. The course's reading is to use them to triage SAST output and draft fixes, keep deterministic SAST in CI, and have a human verify each report.
> Ref: rules/10_security-agentic.md, Key concepts (Static and dynamic testing); Aula/class-10 deck, "Agents as security tools" and "Custom SAST rules encode your own incidents"
