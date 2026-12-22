<h1 align="center">Hi, I'm Kasim Lohar 👋</h1>

<p align="center">
  <a href="https://github.com/kasimlohar">
    <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=20&duration=3000&pause=1000&color=0F766E&center=true&vCenter=true&width=620&lines=I+build+LLM+systems+you+can+measure.;RAG+pipelines+%C2%B7+agent+memory+%C2%B7+eval+harnesses.;If+it+isn't+evaluated%2C+it+isn't+done.;Currently%3A+teaching+agents+to+remember+safely." alt="Typing SVG" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/kasimlohar/engram"><img src="https://img.shields.io/github/stars/kasimlohar/engram?style=flat-square&label=engram%20%E2%AD%90&color=0f766e" /></a>
  <img src="https://img.shields.io/badge/SIH%202025-Grand%20Finalist-orange?style=flat-square" />
  <img src="https://img.shields.io/badge/IEEE%20ICRTAIDS%202025-1st%20Prize-blue?style=flat-square" />
</p>

<p align="center">
  📍 Pune, India · 🎓 AI & Data Science @ SPPU
</p>

```python
class Kasim:
    base       = "Pune, India 🇮🇳"
    studying   = "AI & Data Science @ SPPU"
    builds     = ["RAG pipelines", "agent memory", "eval harnesses", "full-stack apps"]
    shipped    = "engram: memory for agents, audited in Git"
    rule       = "No metric without an eval. No claim without a source."
    hackathons = {"SIH 2025": "Grand Finalist", "IEEE ICRTAIDS 2025": "1st Prize 🥇"}

    def ask_me_about(self):
        return ["hallucination metrics", "hybrid search", "shipping at 3 AM before a demo"]
```

## 🔭 Latest

Shipped **[engram](https://github.com/kasimlohar/engram)** as open source (Apache-2.0): a Git-native knowledge graph that AI agents maintain themselves. It enforces validation and security in code, not just prompts.

## 🚀 Featured Work

### 🧠 [engram](https://github.com/kasimlohar/engram): agent memory you can audit
Agents compile raw evidence into atomic Markdown nodes, with SHA-256 claim-span hashes, all stored in Git.
- Deterministic **ingress / write / egress gates**: PII and secret redaction, a fail-closed review step, tenant RBAC, and defenses against memory-poisoning attacks
- **Hybrid search** plus a disposable **Neo4j bi-temporal graph** projection; Git stays the source of truth
- Zero third-party runtime dependencies · CI · Apache-2.0

`Python` `Neo4j` `Git` `Claude Code` `agent memory`

### 📚 [PARRS](https://github.com/kasimlohar/PARRS): RAG study assistant grounded in your own notes
Students upload PDFs, slides, and docs and get answers with source citations, written in Indian semester-exam formats.
- **93.4% groundedness, 0.8% hallucination rate** across 275 evaluation queries, measured with a self-built eval framework (Recall@5, NDCG, MRR, LLM-as-judge)
- Hybrid dense + BM25 retrieval with cross-encoder re-ranking: **1.4s average end-to-end latency**
- Redis + LRU caching and row-level security for per-user data isolation

`FastAPI` `Next.js` `pgvector` `Groq / Llama 3` `Redis` `Docker` `Cloud Run`

### 📊 DataTrack: AI document automation for Kochi Metro Rail Limited
**Smart India Hackathon 2025 Grand Finalist** · Team Lead (Full-Stack + AI)
- OCR → classification → entity-extraction pipeline for multilingual documents; Gemini extraction hit **92% accuracy**
- Semantic search over the document archive, plus role-based dashboards for multiple teams

`Next.js` `FastAPI` `Supabase` `Gemini` `Pinecone` `AWS S3`

### 🛍️ [Velora](https://github.com/kasimlohar/Velora): multi-vendor marketplace with multimodal AI · [live](https://velora-eight-beta.vercel.app)
- **Visual search**: upload an image and find matching products by embedding similarity
- **Hybrid search** with Reciprocal Rank Fusion over Postgres full-text search and Voyage embeddings
- Order placement in a single atomic Postgres transaction (`SELECT FOR UPDATE`) so stock can't be oversold, plus a tool-calling AI shopping concierge

`Next.js 15` `Supabase` `pgvector` `Gemini` `Voyage AI`

### 🌊 [AquaSafe](https://github.com/kasimlohar/AquaSafe): real-time beach safety system
**IEEE ICRTAIDS 2025: 1st Prize**. Live weather and water conditions, an ML risk-assessment service, community incident reports, and WebSocket alerts.

`React` `Node.js` `MongoDB` `Redis` `Socket.io` `Python ML`

<details>
<summary><strong>More projects</strong></summary>

- **[karpathy-ladder-skills](https://github.com/kasimlohar/karpathy-ladder-skills)**: agent skills that turn LLM output into forms you can check fast (controlled English, validated diagrams, interactive pages), each tested against a no-skill baseline
- **[Canopy](https://github.com/kasimlohar/Canopy)**: AI roadmap generator from project briefs, built for Figma Makeathon 2025 · [live](https://canopy-gray.vercel.app)
- **[WildSpire](https://github.com/kasimlohar/Wildspire)**: adventure-booking platform with JWT auth, REST APIs, and Mapbox geo-search · [live](https://wildspire.vercel.app)

</details>

## 🛠 Stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,ts,fastapi,nextjs,react,nodejs,postgres,redis,docker,gcp,aws,git" />
</p>

<p align="center">
  <strong>AI:</strong> RAG · pgvector · LangChain · Gemini · Groq · Hugging Face · LLM evals · Claude Code agents
</p>

## 📈 GitHub Pulse

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/pulse-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/pulse-light.svg">
    <img alt="Kasim's GitHub stats for this year" src="./assets/pulse-light.svg" width="100%">
  </picture>
</p>

## 🏆 Recognition

- **Smart India Hackathon 2025**: Grand Finalist (DataTrack)
- **IEEE ICRTAIDS 2025**: 1st Prize (AquaSafe)
- **RUTAG Logo Contest**, Office of the PSA, Govt. of India: 1st Runner-Up

## 📫 Connect

**Open to:** AI Engineer and Full-Stack roles (internships and full-time). Feel free to connect or DM!

<p align="center">
  <a href="https://linkedin.com/in/kasimlohar"><img src="https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white" /></a>
  <a href="https://leetcode.com/kasimlohar"><img src="https://img.shields.io/badge/LeetCode-FFA116?style=for-the-badge&logo=leetcode&logoColor=black" /></a>
  <a href="mailto:kasimlohar1@gmail.com"><img src="https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white" /></a>
</p>

<p align="center">
  <i>“Make it work, make it measurable, then make it fast.”</i>
</p>
