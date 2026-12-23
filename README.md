# Centris Career Challenge — AI Mobile War Game Strategic Advisor

An AI-powered, multilingual strategic decision-support web application designed for players of an online mobile strategy/war game. Rather than acting as a generic chatbot, the system evaluates player questions and in-game screenshots against a versioned, evidence-graded knowledge base to deliver actionable, timing-aware strategic advice across spending pathways.

---

## 1. Core Objectives & Rubric Alignment

- **Strategic Accuracy & Evidence Quality (30%):** Separates *verified game mechanics*, *tested strategies*, *emerging hypotheses*, and *unverified claims*, while enforcing season/patch version boundaries so outdated advice is flagged.
- **Decision Engine & Reasoning Architecture (20%):** Evaluates timing (including recommending *no action yet* when waiting for an event cycle is optimal) and structures every answer into:
  1. Recommended action
  2. Reasoning
  3. What to avoid
  4. Whether waiting helps (free/lower-cost event timing)
  5. Longer-term implications across **Free-to-Play**, **Budget-Conscious**, and **High-Budget** pathways
  6. Missing player context to clarify
- **Multilingual & Multimodal Understanding (15%):** Supports **English (`en`)**, **Spanish (`es`)**, **Portuguese (`pt`)**, and **Korean (`ko`)** across UI, prompts, screenshot OCR/analysis, and outputs, backed by a canonical 4-language game glossary.
- **UX & Educational Effectiveness (15%):** Responsive, mobile-first React/TypeScript web interface with screenshot upload, structured decision cards, and an admin panel for knowledge base curation.
- **Scalability, Security & Engineering (15%):** Built on Python (FastAPI), PostgreSQL (`pgvector`), and React/TypeScript, accompanied by load-test benchmarks, a 1,000,000-user capacity model, and a security/data-retention policy.

---

## 2. Planned Repository Structure

    centris-career-challenge/
    ├── backend/                     # Python + FastAPI + PostgreSQL (pgvector)
    │   ├── app/
    │   │   ├── main.py              # FastAPI entrypoint, CORS, rate limiting, Swagger docs
    │   │   ├── core/                # Config (.env) and security (JWT, prompt-injection guards)
    │   │   ├── db/                  # SQLAlchemy session & pgvector initialization
    │   │   ├── models/              # KnowledgeEntry, GlossaryTerm, AdviceAuditLog
    │   │   ├── schemas/             # Pydantic 6-part decision response & evidence schemas
    │   │   ├── services/            # Multimodal LLM provider, pgvector retriever, glossary
    │   │   └── api/                 # /api/v1/advise and /api/v1/admin endpoints
    │   ├── scripts/                 # Reproducible knowledge & 4-language glossary ingestion
    │   ├── tests/                   # Pytest integration & multilingual consistency tests
    │   └── uploads/                 # Temporary local screenshot storage (mirrors S3)
    ├── frontend/                    # React + TypeScript responsive mobile-first web app
    │   └── src/
    │       ├── components/          # DecisionCard, ScreenshotUploader, LanguageSelector, AdminKB
    │       └── api/                 # Typed API client
    ├── docs/                        # Required engineering & architecture deliverables
    │   ├── capacity-model-1m.md     # 1,000,000-user scaling, storage, caching & cost model
    │   └── security-threat-model.md # Threat model, rate limits & screenshot retention policy
    └── README.md

---

## 3. Execution Roadmap

- [x] **Phase 1: Repository & Environment Setup** — Git repo, Python virtual environment, PostgreSQL + `pgvector`.
- [ ] **Phase 2: Database & Ingestion Pipeline** — Versioned knowledge schema, evidence tiers, 4-language canonical glossary, and reproducible ETL loader.
- [ ] **Phase 3: Multimodal Decision Engine** — FastAPI `/advise` endpoint combining screenshot parsing, `pgvector` retrieval, glossary enforcement, and 6-part structured output.
- [ ] **Phase 4: Admin Workflow, Auth & Testing** — Knowledge correction endpoints, JWT auth, `pytest` suite, and `locust` load benchmarks.
- [ ] **Phase 5: Frontend & Scaling Docs** — Mobile-first React/TypeScript UI + 1M-user capacity and security threat model documents.
