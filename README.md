# Kasim Lohar

AI Engineer · AI & Data Science student at SPPU, Pune · SIH 2025 Grand Finalist

Building AI that remembers, reasons and gets things done.

**Open to:** AI Engineer roles, internships and full-time. [LinkedIn](https://www.linkedin.com/in/kasimlohar) · [Email](mailto:kasimlohar1@gmail.com)<br>
**Ask me about:** LLMs, RAG, AI Agents & Automation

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

- **Languages:** ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white) ![SQL](https://img.shields.io/badge/SQL-4479A1?style=for-the-badge)
- **Backend:** ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white) ![Postgres](https://img.shields.io/badge/Postgres-4169E1?style=for-the-badge&logo=postgresql&logoColor=white) ![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
- **LLMs:** ![Claude](https://img.shields.io/badge/Claude-D97757?style=for-the-badge&logo=claude&logoColor=white) ![OpenAI](https://img.shields.io/badge/OpenAI-412991?style=for-the-badge) ![Gemini](https://img.shields.io/badge/Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white) ![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)
- **Agents and RAG:** ![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge&logo=langgraph&logoColor=white) ![MCP](https://img.shields.io/badge/MCP-000000?style=for-the-badge&logo=modelcontextprotocol&logoColor=white) ![pgvector](https://img.shields.io/badge/pgvector-336791?style=for-the-badge&logo=postgresql&logoColor=white) ![Qdrant](https://img.shields.io/badge/Qdrant-DC244C?style=for-the-badge&logo=qdrant&logoColor=white)
- **Evals:** ![Langfuse](https://img.shields.io/badge/Langfuse-0A60FF?style=for-the-badge) ![Ragas](https://img.shields.io/badge/Ragas-6B4FBB?style=for-the-badge)
- **Ship:** ![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white) ![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white) ![AWS](https://img.shields.io/badge/AWS-232F3E?style=for-the-badge)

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
