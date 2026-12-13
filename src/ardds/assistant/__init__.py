"""Optional AI clinical assistant for ARDDS (off by default).

The assistant sits on top of the deterministic engine. It reads a frozen snapshot of what
`ardds.rank.rank()` and `ardds.explain.explain()` already produced and explains it; it never
calls the ranker, changes candidates or feeds model text back into ranking.

Modules
- config     : reads ARDDS_AI_ENABLED and provider settings from the environment
- providers  : replaceable LLM clients (Anthropic, OpenAI-compatible) over plain HTTPS
- context    : immutable CaseContext built from engine output
- alerts     : rule-based clinical alerts (no LLM needed)
- knowledge  : retrieval over HPO, HPOA, Phenopacket Store summary and cited references
- guard      : question scope checks and answer validation (citations, identifiers, R8)
- prompts    : system prompt and context serialisation
- service    : AssistantService that ties the pieces together
"""
