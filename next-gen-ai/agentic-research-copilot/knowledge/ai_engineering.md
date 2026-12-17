# AI Engineering Notes
Agentic systems combine language models with tools, retrieval, memory, orchestration and controls. A robust agent should expose its plan, record tool calls, validate outputs and request human approval for consequential actions.

## Retrieval augmented generation
RAG retrieves relevant source passages before generation. Good systems preserve source identifiers, quote only supported evidence, and abstain when retrieval is weak. Retrieval quality and answer quality should be evaluated separately.

## Model Context Protocol
MCP standardizes how AI applications connect to external tools and data. Tool access should be explicit, scoped and auditable. A tool description is not a substitute for authorization checks.

## Evaluation
Useful agent evaluations measure task completion, evidence coverage, latency, cost, tool correctness, policy compliance and intervention rate—not just whether an answer sounds fluent.
