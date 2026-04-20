# Token Consumption Failure Patterns in LLM Systems

## Executive summary

Rapid token burn in LLM systems is usually multiplicative, not additive. The expensive path is rarely just “one long prompt.” In practice, cost and latency usually come from a stack of repeated inputs and generated artifacts: replayed conversation history, tool schemas, retrieved documents, multimodal assets, internal reasoning tokens, tool results, retries, and agent-to-agent handoffs. Current vendor documentation makes those cost centers explicit: OpenAI counts input, output, and reasoning tokens and notes that reasoning tokens occupy context; Anthropic’s task budgets count thinking, tool calls, tool results, and output; Google’s Gemini docs bill thinking tokens and warn that thought signatures increase later input when they must be passed back. citeturn29view6turn16view0turn21view0

The most dangerous patterns are the ones that replicate large context across turns or branches: full-history replay, large tool catalogs and MCP schemas, verbose tool results and logs, self-consistency and Tree-of-Thought style branching, iterative self-refinement loops, and multi-agent chatter. Public issue reports show that these are not theoretical problems: one GitHub MCP user reported input growth from 34k to 80k tokens after adding the GitHub MCP server; an MCP proposal quantified heavy schema redundancy in large tool lists; an OpenCode issue estimated 3,000–4,000 tokens per message from verbose tool descriptions alone; and a Cherry Studio issue reported 300k+ tokens from an image-bearing MCP tool response. citeturn23view0turn23view1turn23view4turn23view2

Long context does not eliminate the problem. Academic work shows that model quality often deteriorates as context grows, especially when relevant material sits in the middle or when agents operate over long, accumulating trajectories. “Lost in the Middle” showed meaningful retrieval degradation inside long prompts; LOCA-bench later extended that observation to long-running agents; and Anthropic’s context-engineering guidance explicitly treats context as a precious finite resource rather than an invitation to stuff everything into the window. citeturn7search2turn31search1turn22view0

The practical conclusion is blunt: the best token controls are architectural, not rhetorical. Count before you send, keep stable prefixes cacheable, load tools on demand, return only high-signal tool outputs, offload bulky artifacts, compact or mask stale context, cap retry loops, and treat multi-agent fan-out as a budgeted exception rather than the default. Those controls are now directly supported across major vendor platforms through token counting, caching, compaction/context editing, tool search, task budgets, streaming, and batch APIs. citeturn17view0turn19view2turn16view1turn17view3turn29view2turn16view0turn35search0turn35search4turn35search5

## Mechanics and scope

Because you did not specify target models, this report treats “LLMs” generically and uses current documentation from OpenAI, Anthropic, and Google to illustrate mechanics that vary by model family. Those differences matter. Tokenizers differ, context windows differ, reasoning controls differ, and vendor APIs disagree on how much state they preserve automatically. Anthropic explicitly notes that Claude Opus 4.7 may tokenize the same text at roughly 1x to 1.35x the count of Claude Opus 4.6, while Google’s Gemini docs still use the rough heuristic that one token is about four characters. OpenAI’s tokenizer guidance likewise emphasizes that token count depends on the model encoding rather than raw character length. citeturn33view0turn35search14turn29view5

At a high level, a turn’s token cost can be modeled as:

`turn_cost ≈ static_prefix + history + retrieved_context + tool_definitions + media + reasoning + tool_results + visible_output`

For a fan-out system, total cost becomes the sum of that expression across every agent and every turn. That is why five agents each inheriting the same 20k-token working context are already expensive before they do any useful work. This is not vendor-specific magic; it is the arithmetic consequence of carrying forward state and replaying artifacts. citeturn18view2turn21view3turn33view1turn8search3

Several advanced token sinks are easy to miss. OpenAI reasoning models generate internal reasoning tokens that are invisible in raw form but still consume context and are billed as output tokens; OpenAI recommends reserving at least 25,000 tokens for reasoning plus outputs when you start using those models. Google Gemini exposes `thinkingBudget` or `thinkingLevel`, bills thinking tokens, and warns that thought signatures increase later input when carried across turns. Anthropic’s Claude models count tools, tool results, and thinking in long agentic loops, although previous thinking blocks are stripped from subsequent context in many cases. citeturn29view6turn21view0turn33view1

State management is another hidden multiplier. In stateless or manually managed systems, every new request tends to carry the prior transcript again. OpenAI’s conversation-state docs show precisely that manual pattern, and its Realtime API guide says the entire conversation is sent to the model for each response, making later turns more expensive. Anthropic describes the same linear-growth pattern in Claude context windows. Even when native conversation objects or `previous_response_id` are available, OpenAI notes that previous input tokens in the chain are still billed as input. The stateful API helps ergonomics and can improve cache behavior, but it does not make history free. citeturn18view2turn18view0turn34view0turn33view1

Long-context capacity also does not imply uniform long-context performance. OpenAI and Anthropic now expose 1M-token-class models, and Google has long-context Gemini documentation, but the research record is consistent: quality degrades before most systems hit their formal maximum window. That is why “can fit” and “should include” are different questions. citeturn17view5turn33view1turn4view3turn7search2turn31search1

## High-cost patterns

The impact bands below are normalized estimates rather than universal vendor metrics. “Medium” means roughly a 1.3–2x increase in per-turn or per-task tokens, “high” means roughly 2–5x, and “extreme” means more than 5x or recurrent context-window failure. These bands synthesize vendor token mechanics, academic branching methods, and public production bug reports. citeturn18view2turn29view6turn30search1turn23view0

| Pattern | Root cause | Normalized impact | Typical example | Effective mitigation | Primary basis |
|---|---|---:|---|---|---|
| Full-history replay and thread accretion | Each turn carries old messages again, so cost rises with transcript length. | High → extreme | A single assistant thread or IDE chat that keeps growing for hours. | Prefer native conversation references, compact old history, keep only task summary plus current delta. | citeturn18view2turn18view0turn34view0turn33view1 |
| Few-shot and rule laundry lists | Teams stuff prompts with edge cases, examples, and style rules that mostly repeat each turn. | Medium → high | A massive “house style” prompt for every report or every coding run. | Keep only canonical examples; move durable behavior into reusable cached prefixes or model tuning. | citeturn22view0turn4view4 |
| High-effort reasoning and verbose rationale requests | Internal reasoning tokens and long visible explanations expand output dramatically. | Medium → high | Setting high/xhigh reasoning for routine tasks, or asking for exhaustive explanations every turn. | Default to `none` or `low` effort for routine flows; ask for concise rationale, not full reasoning. | citeturn29view6turn17view5turn21view0turn16view5 |
| Self-consistency, Tree-of-Thought, iterative self-refine | Multiple sampled paths, backtracking, or critique/refine passes multiply both input replay and generated output. | High → extreme | Majority voting over 5–10 samples, Tree-of-Thought branching, self-feedback loops. | Use only where evals show material lift; cap branches and repair rounds; externalize verification when possible. | citeturn7search0turn7search1turn8search0turn8search1 |
| Duplicate retrieval from RAG plus memory | The same facts enter through history and retrieved chunks; duplicates add cost and worsen focus. | Medium → high | A Q&A agent that injects the same API facts from both chat memory and retrieved documents. | Dedupe chunks by source/hash, merge overlaps, and summarize memory into distinct decisions rather than verbatim facts. | citeturn26view1turn7search2turn31search1 |
| Multimodal overspecification and raw data embedding | Images, video, audio, PDFs, HTML, JSON, and base64 all tokenize; higher resolution and raw blobs amplify cost fast. | Medium → extreme | High-resolution screenshots, long video clips, raw Swagger/OpenAPI specs, embedded binary data. | Preprocess outside the model, lower media resolution, chunk files, send handles or previews instead of raw blobs. | citeturn21view1turn35search17turn23view2turn25search5 |

| Pattern | Root cause | Normalized impact | Typical example | Effective mitigation | Primary basis |
|---|---|---:|---|---|---|
| Large tool catalogs and MCP schema bloat | Tool names, descriptions, and JSON schemas consume context before real work even starts. | High → extreme | Adding a large MCP server; loading dozens of tools up front. | Tool search, deferred loading, namespaces, top-k tool selection, shared schema references. | citeturn23view0turn23view1turn29view2turn28search0 |
| Verbose tool results, logs, and provenance traces | Tool outputs can dwarf the original problem and then linger in history as dead weight. | High | Shell install logs, raw API dumps, full search traces, gigantic file reads. | Concise/detailed response modes, pagination, truncation, filesystem/object-store offload, programmatic tool calling. | citeturn16view1turn22view1turn22view3turn23view6 |
| Cache-busting dynamic prefixes | Stable content is placed after frequently changing variables, or tools/instructions change mid-session. | Medium → high | Dynamic project metadata appearing before static instructions and tool definitions. | Keep static prefix first, dynamic content last, stable cache keys, avoid mutating tool lists mid-run. | citeturn19view2turn23view3turn16view4turn34view0 |
| Hallucination repair loops and repeated tool calls | The model re-asks, re-calls, or re-explains because it lost state or lacks hard stop conditions. | Medium → high | Duplicate tool invocations, “double answers,” verifier loops with no maximum steps. | Idempotent tool wrappers, explicit stop conditions, retry caps, and grounding via deterministic tools. | citeturn24view0turn24view2turn7search3 |
| Multi-agent chatter and redundant handoffs | Every agent needs prompt, tools, history, and handoff material; cross-talk multiplies replay cost. | High → extreme | Planner/critic/executor/reviewer swarms or many parallel coding subagents. | Start single-agent, spawn only for separable tasks, pass artifacts and summaries instead of full chat histories. | citeturn8search2turn8search3turn30search0turn30search1turn30academia22turn25search12 |
| Missing compaction, context editing, or offloading | Stale tool results and old summaries remain forever; poorly designed summarizers can become their own bloat source. | High | Old tool messages preserved across the whole session; growing moving-summary buffers. | Server-side compaction, context editing, simple observation masking, offload large artifacts to external memory. | citeturn17view3turn16view2turn16view1turn23view7turn23view8turn32search1 |

A useful meta-observation emerges from the research and issue trackers: many “advanced” prompting tricks improve accuracy by spending more tokens, while many “advanced” system mitigations improve cost by removing tokens before the model ever sees them. The former should be gated behind evals. The latter should usually be your default architecture. citeturn7search0turn7search1turn8search0turn30search0turn32search1

## Coding and non-coding manifestations

Public incident reports in entity["company","LangChain","ai tooling company"], entity["company","Microsoft","technology company"] AutoGen, and entity["company","Vercel","web platform company"] AI SDK ecosystems show that coding agents are especially vulnerable because the tool outputs are often much larger than the original task. File reads, diffs, compiler traces, test failures, package-install logs, and repeated tool messages can accumulate faster than user-facing prose. LangChain’s Deep Agents blog responds to exactly this pattern by offloading tool results above 20,000 tokens, truncating old write/edit arguments once the session crosses 85% of the context window, and falling back to summarization only when offloading is no longer enough. Anthropic’s tooling guidance pushes in the same direction: concise response formats, pagination, truncation, and programmatic tool calling so intermediate results never enter the conversation history. citeturn22view3turn22view1turn16view1turn28search1

The coding-specific anti-patterns are consistent. First, developers paste or auto-load far too much codebase context because the model *can* accept it. Second, they preserve full-file contents and old edit arguments when diffs or span-level patches would do. Third, they allow test/build/run loops to re-inject low-signal logs verbatim. Fourth, they fan out to multiple specialized agents before proving that a single agent with deterministic tools and concise state passing is insufficient. That last step is expensive twice over: it multiplies tokens and often introduces coordination noise. Recent papers on efficient multi-agent systems quantify the cost of redundant communication and supervision layers rather than merely complaining about them; they report double-digit token savings from agent pruning, adaptive supervision, or codified interaction formats. citeturn22view2turn30search0turn30search1turn30academia22

Non-coding workflows burn tokens differently but just as quickly. The common anti-pattern there is indiscriminate evidence stuffing: entire PDFs, long meeting transcripts, web research traces, policy manuals, or spreadsheet extracts are pushed into prompt context because they feel “relevant.” Long-context models can ingest that material, but the quality evidence is weak: “Lost in the Middle” found degraded retrieval in the middle of long prompts, LOCA-bench shows long-horizon context growth hurting agent reliability, and Anthropic’s context-engineering note makes the same practical point in product terms. More context frequently means more distractors, not more signal. citeturn7search2turn31search1turn22view0

A second non-coding anti-pattern is provenance inflation. Research agents, legal analysts, and compliance assistants often carry forward citation trails, source snippets, search traces, and structured-output schemas alongside the actual task. Those are useful for auditability, but if you replay the entire provenance graph every turn, you are paying repeatedly for yesterday’s evidence. OpenAI’s prompt-caching docs note that structured output schemas and tool definitions live in the prompt prefix; Anthropic’s token-counting endpoint explicitly counts tools, images, and documents; and Google’s Gemini docs expose separate counts for prompt, cache, thinking, and output tokens. In other words: provenance is not free simply because it is “metadata.” citeturn19view2turn16view3turn21view1

A technical report from entity["company","Chroma","vector database company"] helped popularize the term “context rot,” but the practical insight does not depend on that label: past a certain point, additional context stops helping and starts diluting. The systems that scale best are the ones that treat context as a working set rather than a transcript archive. citeturn31search0turn31search9turn32search1

## Control architecture and decision flow

The most reliable controls are now standard platform features rather than custom hacks. OpenAI, Anthropic, and Google all expose token counting; OpenAI and Google expose prefix caching around 1,024 tokens; Anthropic and OpenAI both now expose server-side compaction or context-editing primitives; OpenAI and Anthropic expose tool search/deferred loading; Anthropic exposes programmatic tool calling to collapse multi-tool chains; and all three major vendors now advertise discounted batch APIs for offline work. citeturn17view0turn16view3turn19view2turn4view2turn17view3turn16view1turn29view2turn28search1turn35search0turn35search4turn35search5

The enforcement heuristics that hold up best in practice are straightforward. Count tokens before every candidate request. Keep the active working set well below the theoretical window for interactive flows; a conservative operational pattern is to compact or offload before the session reaches roughly 80–85% of the available window, and to reserve explicit headroom for output and reasoning. On OpenAI reasoning models, the vendor recommendation is to start with at least 25,000 tokens of reserved headroom for reasoning plus output; LangChain’s 2026 deep-agent harness starts offloading aggressively once the session crosses 85% of the model window. citeturn29view6turn22view3

Cache design is a first-class token optimization problem. OpenAI says exact prefix matches are required and static content should be placed at the beginning of the prompt, with dynamic material at the end. Anthropic gives the same guidance for cache breakpoints, and Google explicitly recommends placing large common content at the beginning to improve cache hits. One subtle but important consequence follows: changing tool lists, system instructions, or other prefix material in the middle of a run is often more expensive than changing the user message itself. Also, caching is cost control, not rate-limit immunity: OpenAI says cached prompts still count toward TPM, Anthropic still counts cached reads in processed totals, and Google notes that token limits include cached tokens. citeturn19view2turn16view4turn4view2

An advanced but useful nuance is that slightly *more* tokens can sometimes reduce total spend if they make a stable prompt cacheable. OpenAI’s 2026 caching guide gives the concrete example of moving from a 900-token prompt to an 1,100-token prompt: if reuse yields a 50% cache rate, total token cost falls by about 33%; at a 70% cache rate, the reduction is about 55%. That is not a contradiction. It is a reminder that repeated prefix tokens behave differently from one-off tokens. citeturn35search9

Tool surfaces should be treated as a routing problem, not a dumping ground. Anthropic recommends tool search once the catalog grows past roughly 20 tools or baseline context usage becomes noticeable, and OpenAI’s tool-search docs position deferred loading as the fix for large function catalogs and MCP servers. The same logic applies to retrieved documents and memory files: selective loading beats universal loading. For actual tool outputs, default to concise modes, pagination, previews, ranges, or filtering. Anthropic even gives a concrete token example where a concise Slack-thread response uses roughly one-third of the tokens of the detailed version. citeturn16view1turn29view2turn22view1

Not every mitigation needs another model call. A 2025 software-engineering study found that simple observation masking could halve cost relative to a raw agent while matching or slightly beating LLM summarization on solve rate. That matters because it means “context management” should not automatically be translated into “run an extra summarizer model every few turns.” Sometimes the cheaper mask or file-pointer approach is the better system. citeturn32search0turn32search1

For serving strategy, separate interactive from offline work. Streaming improves latency and responsiveness, but it does not reduce token count by itself; to actually reduce output tokens, combine streaming with lower verbosity, stop sequences, and explicit length targets. For offline fan-out or large evaluation sweeps, the major vendor batch APIs are materially cheaper: OpenAI, Anthropic, and Google all document 50% batch discounts. citeturn17view4turn29view0turn35search6turn35search0turn35search7turn35search5

The flow below condenses the consumption path documented across current vendor APIs and agent frameworks. citeturn29view6turn16view1turn34view0turn22view3

```mermaid
flowchart TD
    A[User task] --> B[Static prefix<br/>system prompt, examples, schemas, tools]
    B --> C[Conversation history / memory]
    C --> D[Retrieved docs / files / media]
    D --> E[Prefill input tokens]
    E --> F[Reasoning tokens]
    F --> G[Tool calls]
    G --> H[Tool results, logs, traces]
    H --> C
    F --> I[Visible output tokens]
    I --> C
    I --> J{Retry / critique / vote?}
    J -->|yes| E
    J -->|no| K[Final answer]

    L[Parallel agents / subagents] --> B
    L --> C
    L --> D
    L --> E
```

The practical failure mode is simple: every loop and every branch can append new state that becomes input for the next turn. If you do not trim, compact, or offload, the system eventually starts paying more to remember than to think. citeturn33view1turn17view3turn16view2

The decision flow below is the control logic that most reliably prevents that outcome. It is deliberately conservative. citeturn17view0turn19view2turn29view2turn16view1turn35search0

```mermaid
flowchart TD
    A[Build candidate request] --> B[Count estimated input tokens]
    B --> C{Within working budget?}
    C -->|yes| D[Use lowest adequate reasoning/verbosity]
    D --> E{Large tool surface?}
    E -->|yes| F[Use tool search / defer loading]
    E -->|no| G[Send request]
    F --> G

    C -->|no| H[Deduplicate retrieved chunks]
    H --> I[Compact history / mask stale observations]
    I --> J[Offload large files, logs, tool results]
    J --> K[Reduce tools, examples, and schemas]
    K --> L{Still over budget?}
    L -->|no| D
    L -->|yes| M[Split task or narrow scope]

    G --> N{Loop count > cap or retries > cap?}
    N -->|yes| O[Stop and summarize blocker]
    N -->|no| P[Continue]
```

## Token Guard skill template

The template below operationalizes the strongest recurring guidance from current vendor docs, recent research, and public issue reports: token counting before send, stable-prefix caching, deferred tool loading, concise tool outputs, offloading and compaction, capped reasoning and retries, and batch routing for offline work. The thresholds are starting defaults, not immutable laws; they should be tuned to the target model, tokenizer, reliability requirements, and workload shape. citeturn17view0turn19view2turn16view1turn16view0turn29view6turn35search0turn35search4turn35search5

```md
# Token Guard

## Purpose
Minimize total token spend without materially reducing task success.

## Required configuration
- MODEL_CONTEXT_WINDOW={{model_context_window}}
- MAX_TURN_INPUT_TOKENS={{max_turn_input_tokens}}
- MAX_OUTPUT_TOKENS={{max_output_tokens}}
- MODE={{interactive|batch}}
- TOOL_COUNT={{tool_count}}
- COST_SENSITIVITY={{low|medium|high}}

## Non-negotiable rules
1. Count tokens before every model call.
2. Keep static prefix content before dynamic content.
3. Never replay unchanged history if the platform supports native conversation references.
4. Do not request or emit full chain-of-thought unless it is explicitly required and budgeted.
5. Prefer concise answers, concise tool calls, and concise tool outputs by default.
6. Prefer diffs, spans, ranges, summaries, previews, and file handles over raw dumps.
7. Load only the relevant tools and documents needed for the current turn.
8. Cap retries and branch counts. If the cap is hit, stop and summarize the blocker.

## Budget policy
- Soft warning threshold: 70% of the working context window.
- Compaction/offload threshold: 85%.
- Hard stop / split-task threshold: 95%.
- Reserve 15% to 25% headroom for output and reasoning.
- If using reasoning models, start with explicit headroom for reasoning tokens.
- If MODE=batch, prefer cheaper asynchronous batch execution where available.

## Context shaping policy
- Deduplicate retrieved chunks by source ID, hash, or semantic near-duplicate check.
- Merge overlapping chunks before prompt assembly.
- Replace old history with a compact state summary containing only:
  - current goal
  - constraints
  - decisions already made
  - open questions
  - artifact pointers
- For code work, send changed spans or diffs; avoid sending whole files unless a full rewrite is necessary.
- For logs, keep:
  - first N lines
  - last N lines
  - lines matching error/warning patterns
  - a token count and file pointer for the full log

## Tool policy
- If TOOL_COUNT > 20, use tool search or deferred loading.
- Every tool should support response_format=concise|detailed if possible.
- Default response_format=concise.
- Never return raw tool output larger than {{max_inline_tool_tokens}} tokens inline.
- For oversized tool output:
  - store it externally
  - return a file/path/object reference
  - include a very short preview
  - include token count
- Prefer batched/programmatic tool execution over repeated small tool loops.

## Reasoning policy
- Default reasoning effort to the lowest setting that meets quality targets.
- Do not enable self-consistency, majority voting, debate, or critique/refine loops by default.
- Only enable expensive reasoning scaffolds when evals show a meaningful accuracy win.
- Max self-repair attempts: 2.
- Max candidate samples for voting: 3.
- Max planner/critic loop depth: 2.

## Agent policy
- Default to a single agent.
- Spawn subagents only when subtasks are clearly separable.
- Handoffs must contain:
  - short task summary
  - constraints
  - artifact pointers
  - expected deliverable
- Handoffs must not contain the full prior transcript.
- Shared artifacts should be serialized to external memory/storage once, then referenced.

## Output policy
- Default verbosity: low.
- Prefer bullet-light, dense-but-clear answers.
- Use explicit length targets when possible.
- Use stop sequences or equivalent controls for bounded list generation.
- Stream outputs longer than {{stream_threshold_tokens}} tokens.

## Caching policy
- Stable instructions, examples, schema, and durable tool definitions belong at the front.
- Dynamic variables belong at the end.
- Do not mutate tool lists or system instructions mid-session unless necessary.
- Reuse cache keys consistently when the platform supports them.

## Telemetry policy
Log the following fields for every request:
- estimated_input_tokens
- actual_input_tokens
- output_tokens
- reasoning_tokens
- cached_tokens
- retrieved_tokens
- tool_schema_tokens
- tool_result_tokens
- retry_count
- branch_count
- compaction_events
- truncation_events
- cost_estimate

## Enforcement pseudocode
if estimate_input_tokens() > MAX_TURN_INPUT_TOKENS:
    dedupe_retrieval()
    compact_history()
    offload_large_artifacts()
    reduce_tools_and_examples()

if estimate_input_tokens() > MAX_TURN_INPUT_TOKENS:
    split_task_or_return_budget_error()

if retry_count > 2 or branch_count > 3:
    stop_and_report_blocker()

## Sample system prompt fragment
You are operating under a strict token budget.
Be accurate, but economical.
Prefer concise reasoning, concise tool use, and concise outputs.
Use summaries, diffs, ranges, and references instead of raw dumps.
Never request or emit unnecessary chain-of-thought.
When context is large, keep only decisions, constraints, open questions, and artifact pointers.
Before any expensive step, check whether a cheaper cache, summary, or existing artifact is sufficient.

## Sample compression prompt
Compress the material below to <= {{TARGET_TOKENS}} tokens.
Keep only:
- task goal
- constraints
- decisions already made
- unresolved questions
- artifact references
Remove repetition, examples, prose, and low-signal logs.

## Sample retrieval reducer prompt
Select at most {{K}} chunks.
Reject near-duplicates.
Prefer chunks with unique facts, definitions, or error messages.
Output only chunk IDs plus one-line reasons.

## Sample tool error contract
Result too large to return inline.
Retry with one or more of:
- narrower path
- smaller time range
- pagination cursor
- filter query
- concise response_format
- reduced media resolution
```

If you adopt nothing else from this report, adopt this rule: every token that enters the active context should have a job. If it does not directly improve the next decision, it belongs in cache, storage, a summary, or nowhere at all. That principle is the common thread across the vendor docs, the research literature, and the real-world failure reports. citeturn22view0turn16view1turn17view3turn32search1