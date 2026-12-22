# Kasim Lohar

**AI Engineer · AI & Data Science student at SPPU, Pune · SIH 2025 Grand Finalist**

I build LLM systems where the guardrails and the evals live in code: agent memory, RAG, and AI-powered full-stack apps.

**Open to:** AI Engineer roles, internships and full-time.<br>
**Ask me about:** agent memory and memory-poisoning defenses, hybrid search with reciprocal rank fusion, cross-encoder reranking, RAG evals with LLM-as-judge, and answers grounded in cited sources.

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

<details>
<summary>Limits I'm honest about</summary>

- The benchmark runs on a synthetic 13-node demo vault and is marked experimental. "Recall" means the fact appears in the retrieved text.
- engram is beta (0.x). The on-disk format is the stable contract; CLI flags may still change before 1.0.

</details>

### PARRS: a study assistant that only answers from your notes

Students upload PDFs, slides and docs. PARRS answers in six exam formats (2-mark, 5-mark, long answer, MCQ and more), cites the document and page, and says so when the material doesn't hold the answer instead of guessing.

- Hybrid retrieval: vector search with a 0.65 similarity floor plus PostgreSQL full-text search, merged with reciprocal rank fusion, then reranked by a CPU cross-encoder.
- A built-in eval harness measures Recall@5, MRR and NDCG, plus an LLM-as-judge audit of groundedness and hallucination.
- Redis caching, per-user rate limits, and row-level security so each student sees only their own data.

<details>
<summary>Limits I'm honest about</summary>

- The first retrieval baseline used template-written test questions, which made the scores unreliable. I'm re-running it with LLM-written questions before I publish accuracy numbers.

</details>

### Velora: a marketplace with multimodal search

- **Photo search:** Gemini describes an uploaded photo, Voyage AI embeds the description, and pgvector finds the closest products.
- **Hybrid search:** reciprocal rank fusion over PostgreSQL full-text search and 1024-dimension embeddings.
- **No overselling:** orders are placed in one Postgres transaction that locks stock rows (`SELECT FOR UPDATE`), and row-level security on every table is covered by its own test suite.
- **AI shopping assistant:** a streaming chat that calls catalog tools for live stock and product links.

<details>
<summary>Limits I'm honest about</summary>

- Checkout runs on a simulated payment processor, so no real money moves.

</details>

## Stack

- **AI and LLM:** RAG · hybrid search (pgvector + full-text, RRF) · cross-encoder reranking · LLM-as-judge evals · Gemini · Groq Llama 3.3 · Voyage AI · Vercel AI SDK
- **Backend and data:** Python · FastAPI · PostgreSQL / Supabase · pgvector · Redis · Neo4j
- **Frontend:** TypeScript · Next.js · React · Tailwind CSS · shadcn/ui
- **Tooling:** Docker · GitHub Actions · Vitest · Claude Code · OpenCode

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
