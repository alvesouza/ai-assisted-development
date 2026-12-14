# Course programme - AI-Assisted Software Development

**Foundational classes** (deep narration, `/speechify` Step 4b): 01, 02, 03.

> Tier-2 file, loaded on demand. Source of truth: the syllabus research of 2026-12-11, copied
> verbatim to `.agent/notes/syllabus-research.md`. Course page: `Aula/COURSE.md`; plan:
> `Map/class-plan.md`; books found/missing: `Livros/BOOKS.md`.

## Course identity

Self-study course on using AI coding agents and LLMs across the whole software lifecycle: how
LLMs work, prompting and specs, agent internals, tools and MCP, context engineering, agentic
workflows, testing, review, legacy code, security, evals, LLM applications, delivery, and
architecture. 14 units, one per week (or 12 weeks merging 1–2 and 13–14). Code: **Python**
(most labs) and **C#** (.NET labs 08, 09; C# variant of 07). Not a for-credit course: the
grading rules in `rules/00_estilo_avaliacao.md` are used for self-assessment.

## Model courses

| Role | Course | Term / instructor | URL |
|---|---|---|---|
| Primary | Stanford CS146S *The Modern Software Developer* | Fall 2025 and Fall 2026, Mihail Eric | <https://themodernsoftware.dev> (F25 archive <https://themodernsoftware.dev/fall2025>); assignments <https://github.com/mihail911/modern-software-dev-assignments> |
| Supplement (Ivy, research depth) | Cornell CS 6158 *Software Engineering in the Era of AI* | Fall 2026, Saikat Dutta | <https://www.cs.cornell.edu/courses/cs6158/2026fa/> |
| Supplement (agent foundations) | UC Berkeley CS294/194-196 *Large Language Model Agents* | Fall 2024, Dawn Song and Xinyun Chen | <https://rdi.berkeley.edu/llm-agents/f24> |
| Supplement (method) | Brown CSCI 1970KF *Agentic Studio* | Spring 2026 (Fisler, Krishnamurthi, Littman per Brown news; syllabus names "Kathi") | <https://cs.brown.edu/courses/csci1970kf/agentic-spr-2026/> |

Why Stanford and not an Ivy course: no Ivy course publishes a practitioner-level, week-by-week
syllabus on AI coding agents (see the verdict table in `.agent/notes/syllabus-research.md` §0).
CS146S gaps this course fills: evaluation methodology, legacy code, LLM application building,
security depth, testing theory, agent foundations (syllabus §1, "Gaps").

Standing lab rules (from Brown): commit the agent transcript; write a 300-word reflection
without AI; the agent's tests pass review before its code does.

## Unit × bibliography

Abbreviations: PP = Hunt & Thomas, *The Pragmatic Programmer* (1st ed., 2000; §n = section);
GBC = Goodfellow, Bengio & Courville, *Deep Learning* (2016); Géron = *Hands-On Machine Learning
with Scikit-Learn and TensorFlow* (1st ed., 2017); BT = Biswas & Talukdar, *Building Agentic AI
Systems* (2025); AIMA = Russell & Norvig, *Artificial Intelligence: A Modern Approach* (3rd ed.,
2010); GoF = Gamma et al., *Design Patterns*; FSA = Richards & Ford, *Fundamentals of Software
Architecture* (2020); SAHP = Ford et al., *Software Architecture: The Hard Parts* (2021); CD =
Humble & Farley, *Continuous Delivery* (2010); ACC = Forsgren, Humble & Kim, *Accelerate* (2018);
DDIA = Kleppmann, *Designing Data-Intensive Applications* (2018); MLDP = Lakshmanan, Robinson &
Munn, *Machine Learning Design Patterns* (2020); WELC = Feathers, *Working Effectively with
Legacy Code* (2004); AAS = Bell et al., *Agile Application Security* (2017); PE = Berryman & Ziegler,
*Prompt Engineering for LLMs* (2024); SLP = Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft
of 2020-12-30); SEG = Winters, Manshreck & Wright, *Software Engineering at Google* (2020); APOSD = Ousterhout,
*A Philosophy of Software Design* (2nd ed., 2021); Fowler = *Refactoring* (2nd ed., 2018); AIE = Huyen, *AI Engineering* (2025); SLP25 = the SLP 3rd ed. draft of 12 Jan 2025.
Chapter numbers were confirmed against the tables of contents of the copies in `Livros/`.

| Unit | Title | Primary | Supporting | Model-course lecture |
|---|---|---|---|---|
| 01 | How LLMs work | GBC ch 5, 6, 10 | SLP25 Ch. 2 (§2.5 BPE), 3, 7, 9, 10, 12; AIE Ch. 2, 9; PE Ch. 2, 3; Géron ch 1, 10, 14; BT ch 1; Karpathy, Alammar, Vaswani, *Lost in the Middle*, *Context Rot* | CS146S F25 Wk 1; F26 Wk 1 |
| 02 | Prompting and specs | PP ch 7 (§36, §39, §40), §13 | PE Ch. 4, 5, 7; AIE Ch. 5; SLP25 Ch. 12; BT ch 7; Anthropic/OpenAI prompting guides; OpenSpec | CS146S F25 Wk 1; F26 Wk 2 |
| 03 | Anatomy of a coding agent | AIMA ch 2, 3, 10, 11 | PE Ch. 3, 8; AIE Ch. 6; BT ch 2, 3, 5; *Building effective agents*; ReAct; SWE-agent | CS146S F25 Wk 2; F26 Wk 1; Berkeley F24 |
| 04 | Tool use and MCP | BT ch 5 | PE Ch. 8; GoF ch 4 (Adapter, Facade, Proxy), ch 5 (Command); MCP spec; *Writing effective tools* | CS146S F25 Wk 2–3; F26 Wk 2 |
| 05 | Context engineering | BT ch 7 | PE Ch. 5, 6; AIE Ch. 5, 6; PP §14, §15, §17, §42; FSA ch 3; Anthropic context engineering, skills; Claude Code memory/hooks | CS146S F25 Wk 3; F26 Wk 2–5 |
| 06 | Agentic workflows | BT ch 4, 6, 7 | PE Ch. 9; AIE Ch. 6; PP §10, §11; AIMA ch 11; Claude Code best practices; Reflexion; Huang et al. | CS146S F25 Wk 4; F26 Wk 4, 8 |
| 07 | Testing AI code | PP §21, §23, §34, §43 | SEG Ch. 11–14; Fowler Ch. 4; CD ch 4, 8; WELC ch 13; HumanEval; Self-Debug | CS146S F25 Wk 6; Cornell CS 6158; Brown |
| 08 | AI code review | GoF ch 1, 2; PP §7, §8, §26 | SEG Ch. 9, 19, 20; APOSD Ch. 2, 4, 5; Fowler Ch. 3; FSA ch 3, 6; AAS ch 10; Cloudflare, Greptile, Graphite | CS146S F25 Wk 7; F26 Wk 6 |
| 09 | Legacy code and refactoring | WELC ch 1–4, 13, 16, 22, 25 | Fowler Ch. 1–3, 6, 10; SEG Ch. 15, 22; APOSD Ch. 16; PP §18, §31, §33; SAHP ch 4, 5; SWE-bench; Agentless; OpenHands | Cornell CS 6158 (code translation); Berkeley F24 (SWE-agent, OpenHands) |
| 10 | Security of agentic systems | BT ch 9, 8 | AIE Ch. 5, 10; ACC ch 6; CD ch 9; AAS ch 6, 8, 11; OWASP LLM Top 10; lethal trifecta; CaMeL | CS146S F25 Wk 6; F26 Wk 7; Cornell CS 6158 |
| 11 | Evals | GBC ch 11 | AIE Ch. 3, 4; PE Ch. 10; SLP25 Ch. 4 (§4.7–4.9), §10.4, §12.6; Géron ch 2, 3; AIMA ch 18; MLDP ch 5, 6; *Demystifying evals*; error bars; METR RCT | Cornell CS 6158; Berkeley Agentic AI F25 |
| 12 | LLM applications | DDIA ch 1, 3, 4, 11 | AIE Ch. 2, 4, 6, 7, 10; PE Ch. 4, 5, 7; SLP25 Ch. 6, 14; MLDP ch 2, 5, 6; BT ch 10; FSA ch 4–5; RAG paper; Claude tool use, Agent SDK | Berkeley F24 (LlamaIndex, DSPy, RAG) |
| 13 | Delivery and impact | CD ch 1, 3, 5, 7, 10 | SEG Ch. 7, 16, 23, 24; AIE Ch. 10; ACC ch 2, 4, 5; DDIA ch 1; AAS ch 13; DORA 2025; SRE book | CS146S F25 Wk 9; F26 Wk 8–9 |
| 14 | Architecture and capstone | FSA ch 2, 18, 19, 22; SAHP ch 1, 15 | APOSD Ch. 3, 4, 11; SEG Ch. 1; ACC ch 7–11; PP §41, §46; AIMA ch 26–27; BT ch 11 | CS146S F25 Wk 10; F26 Wk 10 |

## Bibliography

**Primary (on disk)**
- Biswas, A.; Talukdar, W. *Building Agentic AI Systems*. Packt, 2025. — units 1–6, 10, 12, 14. No chapters on coding agents, MCP or evals.
- Hunt, A.; Thomas, D. *The Pragmatic Programmer: From Journeyman to Master*. Addison-Wesley, 2000 (1st ed.; the 2019 20th-anniversary ed. renumbers topics). — units 2, 5–9, 14.
- Russell, S.; Norvig, P. *Artificial Intelligence: A Modern Approach*, 3rd ed. Prentice Hall, 2010. — units 3, 6, 11, 14. Predates LLMs.
- Feathers, M. *Working Effectively with Legacy Code*. Prentice Hall, 2004 (epub). — units 7, 9.
- Humble, J.; Farley, D. *Continuous Delivery*. Addison-Wesley, 2010. — units 7, 10, 13.
- Richards, M.; Ford, N. *Fundamentals of Software Architecture*. O'Reilly, 2020. — units 5, 8, 12, 14.

**Complementary (on disk)**
- Goodfellow, I.; Bengio, Y.; Courville, A. *Deep Learning*. MIT Press, 2016. — units 1, 11. Predates transformers.
- Géron, A. *Hands-On Machine Learning with Scikit-Learn and TensorFlow*, 1st ed. O'Reilly, 2017 (epub). — units 1, 11.
- Gamma, E.; Helm, R.; Johnson, R.; Vlissides, J. *Design Patterns: Elements of Reusable Object-Oriented Software* (Pearson 2016 printing of the 1994 book). — units 4, 8.
- Ford, N.; Richards, M.; Sadalage, P.; Dehghani, Z. *Software Architecture: The Hard Parts*. O'Reilly, 2021. — units 9, 14.
- Forsgren, N.; Humble, J.; Kim, G. *Accelerate*. IT Revolution, 2018. — units 10, 13, 14.
- Kleppmann, M. *Designing Data-Intensive Applications*. O'Reilly, 2017/2018. — units 12, 13.
- Lakshmanan, V.; Robinson, S.; Munn, M. *Machine Learning Design Patterns*. O'Reilly, 2020 (epub). — units 11, 12.
- Bell, L.; Brunton-Spall, M.; Smith, R.; Bird, J. *Agile Application Security*. O'Reilly, 2017 (epub; on disk, not in the syllabus research; chapters confirmed from its TOC). — units 8, 10, 13.

**Arrived 2026-12-12 (on disk; were in the missing-books table; chapters confirmed from each file's TOC)**
- Berryman, J.; Ziegler, A. *Prompt Engineering for LLMs: The Art and Science of Building Large Language Model-Based Applications*. O'Reilly, 2024 (1st ed.; file `Prompt Engineering for LLMs_ ... (2024, O’Reilly Media) ... libgen.li.pdf`). Complementary, by GitHub Copilot engineers: how LLMs see text (Ch. 2), chat and RLHF (Ch. 3), the application loop (Ch. 4), prompt content, few-shot and RAG (Ch. 5), assembling the prompt (Ch. 6), the completion and logprobs (Ch. 7), tools and ReAct (Ch. 8), workflows (Ch. 9), evaluation incl. LLM-as-judge (Ch. 10). — units 1–6, 11, 12. Six "Now, You Try!" boxes are its only exercises (L02 Q8, L03 Q9 use two of them).
- Jurafsky, D.; Martin, J. H. *Speech and Language Processing*, 3rd ed. draft of 30 Dec 2020 (free draft; file `Speech and Language Processing ... (2020) ... libgen.li.pdf`). Complementary: BPE tokenization (§2.4.3), n-gram LMs and perplexity (Ch. 3), evaluation and significance testing (§4.7–4.9), embeddings (Ch. 6), neural LMs (Ch. 7), transformers (§9.4), IR-based QA (Ch. 23). — units 1, 11, 12. This build predates the LLM, post-training and RAG chapters of later drafts (its Ch. 10 is an empty stub). End-of-chapter exercises in Ch. 2–4, 8, 12–26 (L01 Q10 uses Ex. 3.12); Ch. 5–7, 9–11 and 23 have empty exercise sections.
- Winters, T.; Manshreck, T.; Wright, H. *Software Engineering at Google: Lessons Learned from Programming Over Time*. O'Reilly, 2020 (1st ed.; free online). Complementary: code review (Ch. 9, 19), testing (Ch. 11–14), deprecation and large-scale changes (Ch. 15, 22), static analysis (Ch. 20), productivity measurement (Ch. 7), version control, CI and CD (Ch. 16, 23, 24). — units 7, 8, 9, 13, 14. No exercises.
- Ousterhout, J. *A Philosophy of Software Design*, 2nd ed. Yaknyam Press, 2021 (epub, 22 chapters). Complementary: complexity (Ch. 2), strategic vs tactical programming (Ch. 3), deep modules (Ch. 4), information hiding (Ch. 5), design it twice (Ch. 11), modifying existing code (Ch. 16). — units 8, 9, 14. No exercises.
- Fowler, M. *Refactoring: Improving the Design of Existing Code*, 2nd ed. Addison-Wesley, 2018 (JavaScript examples; the file is a web-reader print with no printed page numbers, cite chapter and refactoring name). Primary for the refactoring catalogue: first example (Ch. 1), principles (Ch. 2), bad smells (Ch. 3), building tests (Ch. 4), catalogue (Ch. 6–12). — units 7, 8, 9. No exercises. The German 1999 translation that was on disk earlier was removed.

**Arrived 2026-12-14 (on disk; the last two books of the missing-books table; chapters confirmed from each file's TOC)**
- Huyen, C. *AI Engineering: Building Applications with Foundation Models*. O'Reilly, 2025 (1st ed., 535 pp.; file `AI Engineering_ Building Applications with Foundation Models{Chip Huyen}(2025, O&_039_Reilly Media){107718120} libgen.li.pdf`). Complementary, and the best single book for units 11–12: foundation models, post-training and sampling (Ch. 2), evaluation methodology incl. perplexity, functional correctness and AI as a judge (Ch. 3), evaluating AI systems and model selection (Ch. 4), prompt engineering incl. defensive prompt engineering (Ch. 5), RAG and agents incl. planning, failure modes and memory (Ch. 6), finetuning (Ch. 7), dataset engineering (Ch. 8), inference optimization (Ch. 9), application architecture, guardrails, gateways, caches, monitoring and user feedback (Ch. 10). — units 1–3, 5, 6, 10–13. No exercises.
- Jurafsky, D.; Martin, J. H. *Speech and Language Processing*, 3rd ed. draft of 12 Jan 2025 (free draft, 599 pp.; file `Speech and Language Processing_ An Introduction to Natural Language Processing, Computational Lin...{Daniel Jurafsky, James H. Martin}(2025){115911903} libgen.li.pdf`; printed page + 8 = PDF page). Supersedes the 2020 build as the SLP reference: subword tokenization/BPE (§2.5), n-gram LMs and perplexity (Ch. 3), evaluation and significance testing (§4.7–4.9), embeddings (Ch. 6), the transformer (Ch. 9), large language models, sampling and pretraining (Ch. 10), model alignment, prompting and in-context learning incl. instruction tuning, chain-of-thought, RLHF and DPO (Ch. 12), question answering, IR and RAG (Ch. 14). — units 1, 2, 11, 12. Exercises only in Ch. 2–4 (regex, edit distance, n-grams, naive Bayes; Ch. 3 matches the 2020 build), 13 (chrF, MT) and 15–24; none in Ch. 5–12, and Ch. 14's exercise section is empty, so no list exercise comes from the new chapters. The 2020 build stays on disk because L01 Q10 cites its Ex. 3.12 with its page numbers.

**Reference**
- Russell & Norvig, *Instructor's Manual: Exercise Solutions for AIMA 3rd ed.* (2010). — answers to AIMA exercises (units 3, 6).
- Web sources per unit: see each `rules/NN_*.md` header. All Anthropic, Claude Code, MCP, OWASP, DORA, METR and arXiv links were fetched in the syllabus research session; X/Twitter posts and gated slides were not.

## Missing books that would improve the course

From the syllabus research §4; verification marks kept.

None missing as of 2026-12-14. Berryman & Ziegler, Winters et al., Fowler 2nd ed., Ousterhout 2nd ed. and the SLP3
draft (2020 build) arrived on 2026-12-12; Huyen, *AI Engineering*, and the SLP3 draft of 12 Jan 2025 arrived on
2026-12-14. All moved to the Bibliography above.

Also free and already used: the Google SRE book <https://sre.google/sre-book/table-of-contents/>
and the Kaggle/Google *Agents* whitepaper <https://www.kaggle.com/whitepaper-agents>.

## Directory structure

| Dir | Purpose |
|---|---|
| `Aula/` | `COURSE.md`, `_preamble.tex`, one Beamer deck per unit in `class-NN/` |
| `Labs/` | lab index `README.md`; one `lab-NN-<slug>/` per unit |
| `Listas/` | exercise lists; `lista-exam.tex` template |
| `Livros/` | books (gitignored) + `BOOKS.md` |
| `Monitoria/`, `Resolucao/`, `Simulados/`, `Leituras/` | tutorial material, solutions, quiz MD files, readings and narrations |
| `Map/` | Obsidian maps: `class-plan.md`, `books-index.md`, `study-guide.md` |
| `NotebookLM/` | prompts (`slides/`, `audio/`, `video/`) and `sources/` (gitignored) |
| `rules/` | `00`, `01`–`14`, `99`: course rules; the rest are Efficient Token governance packs (study material for units 3–6, 11) |
| `.claude/` | commands, skills, hooks, subagents, settings (study material) |
| `.agent/` | `plans/`, `notes/` (incl. `syllabus-research.md`) |
| `tools/` | `sync_rules.py`, `token_report.py`, `profile.py`, `detect_conventions.py`, `test_hooks.py` |

## Rules index

| File | Content |
|---|---|
| `rules/00_estilo_avaliacao.md` | list / mock-exam style and rubric |
| `rules/01_how-llms-work.md` | unit 01 |
| `rules/02_prompting-specs.md` | unit 02 |
| `rules/03_coding-agent-anatomy.md` | unit 03 |
| `rules/04_tool-use-mcp.md` | unit 04 |
| `rules/05_context-engineering.md` | unit 05 |
| `rules/06_agentic-workflows.md` | unit 06 |
| `rules/07_testing-ai-code.md` | unit 07 |
| `rules/08_ai-code-review.md` | unit 08 |
| `rules/09_legacy-refactoring.md` | unit 09 |
| `rules/10_security-agentic.md` | unit 10 |
| `rules/11_evals.md` | unit 11 |
| `rules/12_llm-apps.md` | unit 12 |
| `rules/13_delivery-impact.md` | unit 13 |
| `rules/14_architecture-capstone.md` | unit 14 |
