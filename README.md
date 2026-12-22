# Kasim Lohar

**AI Engineer · AI & Data Science student at SPPU, Pune · SIH 2025 Grand Finalist**

Building AI that remembers, reasons and gets things done.

**Open to:** AI Engineer roles, internships and full-time.<br>
**Ask me about:** LLMs, RAG, AI Agents & Automation

[LinkedIn](https://www.linkedin.com/in/kasimlohar) · [Email](mailto:kasimlohar1@gmail.com)

## Selected work

| Project | What it does | Proof | Stack |
| :-- | :-- | :-- | :-- |
| **[engram](https://github.com/kasimlohar/engram)** | Memory for AI agents: cited Markdown nodes in Git, guarded by deterministic gates | ![stars](https://img.shields.io/github/stars/kasimlohar/engram?style=flat-square&label=stars&color=0f766e) · v0.7 on PyPI as `engram-kg` · 51 tests, CI on Python 3.11 to 3.13 | Python · Git · Neo4j |
| **[PARRS](https://github.com/kasimlohar/PARRS)** | Ask your own study notes and get cited, exam-format answers | [Live demo](https://parrs.vercel.app) · eval harness · 1.4 s average latency over 275 eval queries | FastAPI · Next.js 16 · pgvector · Gemini |
| **[Velora](https://github.com/kasimlohar/Velora)** | Multi-vendor marketplace with photo search and an AI shopping assistant | [Live demo](https://velora-eight-beta.vercel.app) · row-level security test suite · 20-query search benchmark | Next.js 15 · Supabase · pgvector · Voyage AI |

### engram: agent memory you can audit

Most agent memory re-retrieves loose chunks at query time. engram compiles evidence into small Markdown nodes whose claims carry SHA-256 hashes of the exact source text, and every read and write goes through checks written in code, not in a prompt. Git stays the source of truth.

```mermaid
flowchart LR
    I[New input] --> IN["Ingress<br/>allowlist, redact secrets and PII"]
    IN --> S[("Sources<br/>immutable, in Git")]
    A[Agent writes a node] --> WG["Write gate<br/>5-stage checks, re-hash every claim"]
    S --> WG
    WG -->|pass| W[("wiki/ + .claims/<br/>in Git")]
    WG -->|fail| Q[Quarantine]
    W --> EG["Egress<br/>tenant and ACL checks"]
    EG --> C[Agent context]
    W -.-> P["Search index and Neo4j graph<br/>disposable copies"]
```

- On the repo's 10-task demo benchmark, engram recalls 0.95 of the facts versus 0.88 for plain grep, keeps every citation verifiable, and uses 13% fewer context tokens.
- Zero third-party runtime dependencies in the core, and an opt-in installer for Claude Code, OpenCode and Antigravity.

### PARRS: a study assistant that only answers from your notes

Students upload PDFs, slides and docs. PARRS answers in six exam formats (2-mark, 5-mark, long answer, MCQ and more), cites the document and page, and says so when the material doesn't hold the answer instead of guessing.

- Hybrid retrieval: vector search with a 0.65 similarity floor plus PostgreSQL full-text search, merged with reciprocal rank fusion, then reranked by a CPU cross-encoder.
- A built-in eval harness measures Recall@5, MRR and NDCG, plus an LLM-as-judge audit of groundedness and hallucination.
- Redis caching, per-user rate limits, and row-level security so each student sees only their own data.

### Velora: a marketplace with multimodal search

- **Photo search:** Gemini describes an uploaded photo, Voyage AI embeds the description, and pgvector finds the closest products.
- **Hybrid search:** reciprocal rank fusion over PostgreSQL full-text search and 1024-dimension embeddings.
- **No overselling:** orders are placed in one Postgres transaction that locks stock rows (`SELECT FOR UPDATE`), and row-level security on every table is covered by its own test suite.
- **AI shopping assistant:** a streaming chat that calls catalog tools for live stock and product links.

## Stack

- **Languages:** Python · TypeScript · SQL
- **Front end:** Next.js · Vercel AI SDK
- **Backend:** FastAPI · Pydantic · asyncio
- **Data:** Postgres · Redis · Docling
- **Models:** Claude · OpenAI · Gemini · Groq
- **Serving:** Ollama · vLLM
- **Agents:** LangGraph · MCP · Claude Agent SDK
- **Memory:** Mem0 · Redis
- **RAG:** pgvector · Qdrant · hybrid search · bge-reranker
- **Guardrails:** NeMo Guardrails · Llama Guard
- **Evals:** Langfuse · Ragas · DeepEval
- **Ship:** Docker · GitHub Actions · AWS

## Recognition

- **Smart India Hackathon 2025:** Grand Finalist
- **IEEE ICRTAIDS 2025:** 1st Prize

## GitHub Pulse

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/pulse-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/pulse-light.svg">
    <img alt="Kasim's GitHub stats for this year" src="./assets/pulse-light.svg" width="100%">
  </picture>
</p>
