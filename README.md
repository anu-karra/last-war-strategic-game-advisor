# Last War: Strategic Advisor

An AI-powered, multilingual strategic decision-support web application built for **Last War: Survival**. Rather than acting as a generic chatbot, the system evaluates player questions and in-game screenshots against a versioned, evidence-graded knowledge base in PostgreSQL (`pgvector`) to deliver timing-aware strategic advice across spending pathways in **English (`en`)**, **Spanish (`es`)**, **Portuguese (`pt`)**, and **Korean (`ko`)**.

---

## 1. Core Capabilities & Rubric Alignment

- **Strategic Accuracy & Evidence Quality (30%):** Grades every retrieved knowledge entry across 4 reliability tiers (*verified_mechanic*, *tested_strategy*, *emerging_hypothesis*, *unverified_claim*) and enforces season/patch version boundaries (*All*, *Pre-Season & Season 1*, *Season 1*).
- **6-Part Decision Engine & Reasoning Architecture (20%):** Evaluates event timing (including recommending *no action yet* outside Alliance Duel VS / Arms Race scoring windows) and outputs:
  1. Recommended action
  2. Reasoning
  3. What to avoid
  4. Whether waiting helps
  5. Long-term implications across **Free-to-Play**, **Budget-Conscious**, and **High-Budget** pathways
  6. Missing player context to clarify
- **Multilingual & Multimodal Understanding (15%):** Full UI, prompt, screenshot inspection, and canonical 4-language glossary support (`en`, `es`, `pt`, `ko`) keeping *Last War* heroes, items, and events consistent across languages.
- **UX & Educational Effectiveness (15%):** Mobile-first responsive web interface with structured decision cards, screenshot upload, and an Admin Knowledge Base viewer.
- **Scalability, Security & Engineering (15%):** Built on Python (FastAPI) + PostgreSQL (`pgvector`), complete with `pytest` integration tests, concurrency benchmarks, a 1,000,000-user capacity model, and a security/data-retention policy.

---

## 2. Repository Structure

    last-war-strategic-advisor/
    ├── backend/                     # Python + FastAPI + PostgreSQL (pgvector)
    │   ├── app/
    │   │   ├── main.py              # FastAPI entrypoint, CORS, rate limiting, static UI mount
    │   │   ├── core/config.py       # Environment & retention settings
    │   │   ├── db/session.py        # SQLAlchemy + pgvector initialization
    │   │   ├── models/domain.py     # KnowledgeEntry, GlossaryTerm, AdviceAuditLog
    │   │   ├── schemas/advice.py    # Strict 6-part decision response & evidence schemas
    │   │   ├── services/            # Multilingual embeddings, pgvector retriever, decision engine
    │   │   └── api/                 # /api/v1/advise and /api/v1/admin endpoints
    │   ├── scripts/
    │   │   ├── ingest_kb.py         # Reproducible Last War KB & 4-language glossary loader
    │   │   └── benchmark.py         # Concurrent throughput & latency benchmark runner
    │   ├── tests/test_api.py        # Pytest integration & multilingual test suite
    │   └── requirements.txt
    ├── frontend/
    │   └── index.html               # Mobile-first web app (Advisor + Admin KB tabs, EN/ES/PT/KO)
    ├── docs/
    │   ├── benchmark-results.json   # Measured beta throughput & p50/p95 latency metrics
    │   ├── capacity-model-1m.md     # 1,000,000-user scaling, Redis caching & AWS architecture
    │   └── security-threat-model.md # Threat model, rate limiting & 24h screenshot TTL policy
    └── README.md

---

## 3. Quick Start (Local Setup & Testing)

0. **Clone & Enter Repository:**
   ```bash
   git clone https://github.com/anu-karra/last-war-strategic-game-advisor.git
   cd last-war-strategic-game-advisor
   ```
1. **Configure Environment:** Copy the template and add your PostgreSQL (`pgvector`) URL:
   ```bash
   cp backend/.env.example backend/.env
   ```
2. **Install Dependencies & Seed Knowledge Base:**
   ```bash
   cd backend
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   python3 scripts/ingest_kb.py


4. **Launch the Web App & API Docs:**
   ```bash
   python3 -m uvicorn app.main:app --reload --port 8000
   ```
   - **Web App (Browser):** `http://127.0.0.1:8000`
   - **Interactive API Docs:** `http://127.0.0`
