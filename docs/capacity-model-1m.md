# 1,000,000-User Capacity & Scaling Model — Last War Strategic Advisor

## 1. Beta Benchmark Baseline (Measured)
- **Measured Throughput:** 0.1 req/s (single worker, 8 concurrent threads)
- **Measured Latency:** p50 = 76880.18 ms | p95 = 99093.75 ms
- **Bottlenecks Identified:** Neural embedding inference + PostgreSQL vector similarity scan + multimodal LLM generation.

## 2. Target 1,000,000 Active User Traffic Model
- **DAU (20% of MAU):** 200,000 daily active players
- **Average Queries / DAU:** 3 strategic queries/day = **600,000 requests/day**
- **Average RPS:** ~6.94 req/s | **Peak Event-Window RPS (5x during Alliance Duel reset):** ~35 req/s (burst up to 120 req/s)
- **Screenshot Upload Ratio (30% of queries):** 180,000 images/day (~400 KB avg after client-side WebP compression) = **72 GB/day** ingress.

## 3. Target Production Architecture (AWS)
1. **Compute Tier:** ECS Fargate / EKS auto-scaling group of **6–12 stateless FastAPI replicas** behind an Application Load Balancer (handling 150+ sustained RPS with headroom).
2. **Semantic & Response Cache (Redis):** Cache normalized `(language, spending_tier, season_tag, semantic_cluster_hash)` responses for 15 minutes. Common questions (e.g., *VS Alliance Duel days*, *Kimberly vs. Murphy*) hit Redis in **<5 ms**, cutting LLM & `pgvector` load by **~55%**.
3. **Database Tier (PostgreSQL + pgvector):** Managed RDS/Aurora PostgreSQL with HNSW index (`m=16, ef_construction=64`) on `knowledge_entries.embedding`, read replicas for RAG queries, and monthly range partitioning on `advice_audit_logs`.
4. **Object Storage (S3 + Lifecycle Policy):** Direct pre-signed S3 uploads with an automated **24-hour S3 Lifecycle expiration rule**—keeping steady-state storage capped at **~72 GB** instead of unbounded growth.
5. **AI Inference Cost & Degradation Controls:** Route routine text-only queries to compact models (`gpt-4o-mini` / quantized local workers) and reserve full vision models for screenshot uploads; shed non-essential telemetry under extreme load while preserving cached strategic lookup.
