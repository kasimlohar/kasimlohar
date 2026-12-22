# Kasim Lohar

<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/mascot.svg"><img align="right" width="280" src="./assets/mascot-light.svg" alt="Pixel-art AI engineer mascot that blinks, thinks, types and hops"></picture>

AI Engineer&nbsp;&nbsp;·&nbsp;&nbsp;AI & Data Science student at SPPU, Pune&nbsp;&nbsp;·&nbsp;&nbsp;SIH 2025 Grand Finalist

Building AI that remembers, reasons and gets things done.

**Open to:** AI Engineer roles, internships and full-time.<br>
**Ask me about:** LLMs, RAG, AI Agents & Automation

<a href="https://www.linkedin.com/in/kasimlohar"><img src="https://skillicons.dev/icons?i=linkedin" height="36" alt="LinkedIn"></a>&nbsp;
<a href="mailto:kasimlohar1@gmail.com"><img src="https://skillicons.dev/icons?i=gmail" height="36" alt="Email"></a>&nbsp;
<a href="https://x.com/codedrift_k"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/x-dark.svg"><img src="./assets/x-light.svg" height="36" alt="X"></picture></a>&nbsp;
<a href="https://www.instagram.com/kasim.lohr/"><img src="https://skillicons.dev/icons?i=instagram" height="36" alt="Instagram"></a>

## Selected work

| Project | What it does | Try it |
| :-- | :-- | :-- |
| **[engram](https://github.com/kasimlohar/engram)** | Memory for AI agents: cited Markdown nodes in Git, guarded by deterministic gates | `pip install engram-kg` |
| **[PARRS](https://github.com/kasimlohar/PARRS)** | Ask your own study notes and get cited, exam-format answers | [Live demo](https://parrs.vercel.app) |
| **[Velora](https://github.com/kasimlohar/Velora)** | Multi-vendor marketplace with photo search and an AI shopping assistant | [Live demo](https://velora-eight-beta.vercel.app) |

### engram: agent memory you can audit

<sub>Python · Git · Neo4j</sub>

Most agent memory re-retrieves loose chunks at query time. engram compiles evidence into small Markdown nodes whose claims carry SHA-256 hashes of the exact source text, and every read and write goes through checks written in code, not in a prompt. Git stays the source of truth.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 25, "nodeSpacing": 20, "useMaxWidth": false}}}%%
flowchart LR
    IN[Ingress] --> S[(Sources)]
    S --> A[Agent write]
    A --> WG[Write gate]
    WG -->|fail| Q[Quarantine]
    WG -->|pass| W[(Wiki)]
    W --> EG[Egress]
    EG --> C[Agent context]
    W -.-> X[Index / graph]
```

- **How it flows:** ingress redacts secrets and PII into immutable sources in Git. The write gate runs 5-stage checks and re-hashes every claim, quarantining what fails. Egress applies tenant and ACL checks before anything reaches an agent. The search index and Neo4j graph are disposable copies.
- On the repo's 10-task demo benchmark, engram recalls 0.95 of the facts versus 0.88 for plain grep, keeps every citation verifiable, and uses 13% fewer context tokens.
- v0.7 on PyPI as `engram-kg`, with 51 tests and CI on Python 3.11 to 3.13. Zero third-party runtime dependencies in the core, and an opt-in installer for Claude Code, OpenCode and Antigravity.

### PARRS: a study assistant that only answers from your notes

<sub>FastAPI · Next.js 16 · pgvector · Gemini</sub>

Students upload PDFs, slides and docs. PARRS answers in six exam formats (2-mark, 5-mark, long answer, MCQ and more), cites the document and page, and says so when the material doesn't hold the answer instead of guessing.

- Hybrid retrieval: vector search with a 0.65 similarity floor plus PostgreSQL full-text search, merged with reciprocal rank fusion, then reranked by a CPU cross-encoder.
- A built-in eval harness measures Recall@5, MRR and NDCG, plus an LLM-as-judge audit of groundedness and hallucination. Average latency is 1.4 s over 275 eval queries.
- Redis caching, per-user rate limits, and row-level security so each student sees only their own data.

### Velora: a marketplace with multimodal search

<sub>Next.js 15 · Supabase · pgvector · Voyage AI</sub>

- **Photo search:** Gemini describes an uploaded photo, Voyage AI embeds the description, and pgvector finds the closest products.
- **Hybrid search:** reciprocal rank fusion over PostgreSQL full-text search and 1024-dimension embeddings, checked against a 20-query search benchmark.
- **No overselling:** orders are placed in one Postgres transaction that locks stock rows (`SELECT FOR UPDATE`), and row-level security on every table is covered by its own test suite.
- **AI shopping assistant:** a streaming chat that calls catalog tools for live stock and product links.

## Stack

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/stack-pixel-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/stack-pixel-light.svg">
  <img alt="Stack. Languages: Python, TypeScript, SQL. Backend: FastAPI, Postgres, Redis. LLMs: Claude, OpenAI, Gemini, Ollama. Agents and RAG: LangGraph, MCP, pgvector, Qdrant. Evals: Langfuse, Ragas. Ship: Docker, GitHub Actions, AWS." src="./assets/stack-pixel-light.svg" width="100%">
</picture>

## Recognition

- **Smart India Hackathon 2025:** Grand Finalist
- **IEEE ICRTAIDS 2025:** 1st Prize
- **RuTAG Logo Design Contest 2024:** 1st Runner-Up, Office of the Principal Scientific Adviser to the Government of India
- **[Zindi GenAI for Good Challenge](https://zindi.world/competitions/GenAI-for-Good-Challenge):** Rank 157

## GitHub Pulse

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/pulse-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/pulse-light.svg">
    <img alt="Kasim's GitHub stats for this year" src="./assets/pulse-light.svg" width="100%">
  </picture>
</p>
