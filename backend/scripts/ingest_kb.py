import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.db.session import SessionLocal, init_db
from app.models.domain import KnowledgeEntry, GlossaryTerm, EvidenceTier
from app.services.embeddings import embed_text

INITIAL_GLOSSARY = [
    {"term_key": "building_hq", "category": "building", "en": "Headquarters (HQ)", "es": "Cuartel General (CG)", "pt": "Quartel-General (QG)", "ko": "본부 (HQ)"},
    {"term_key": "item_universal_speedup", "category": "item", "en": "Universal Speed-up", "es": "Acelerador Universal", "pt": "Acelerador Universal", "ko": "범용 가속"},
    {"term_key": "item_hero_shard_ur", "category": "item", "en": "UR Hero Shard", "es": "Fragmento de Héroe UR", "pt": "Fragmento de Herói UR", "ko": "UR 영웅 조각"},
    {"term_key": "event_arms_race", "category": "event", "en": "Arms Race / Daily Preparation", "es": "Carrera Armamentista", "pt": "Corrida Armamentista", "ko": "군비 경쟁"},
    {"term_key": "event_alliance_duel", "category": "event", "en": "Alliance Duel (VS)", "es": "Duelo de Alianzas (VS)", "pt": "Duelo de Alianzas (VS)", "ko": "연맹 대결 (VS)"},
    {"term_key": "currency_diamonds", "category": "currency", "en": "Diamonds / Gems", "es": "Diamantes", "pt": "Diamantes", "ko": "다이아몬드"},
    {"term_key": "mechanic_vip_level", "category": "mechanic", "en": "VIP Level", "es": "Nivel VIP", "pt": "Nível VIP", "ko": "VIP 등급"},
]

INITIAL_KNOWLEDGE = [
    {
        "topic_slug": "speedup-usage-timing",
        "title": "Save Speed-ups for Alliance Duel & Arms Race Scoring Windows",
        "content": (
            "Universal, construction, and research speed-ups yield double value when spent during active "
            "Alliance Duel (VS) daily themes and overlapping 4-hour Arms Race windows. Spending speed-ups "
            "outside scoring windows forfeits milestone chests containing UR shards and Diamonds. "
            "Free-to-play and budget players should hoard speed-ups until both windows align."
        ),
        "evidence_tier": EvidenceTier.VERIFIED_MECHANIC,
        "season_tag": "All",
        "game_version": "1.0",
        "source_reference": "In-game Event Rules & Point Table",
    },
    {
        "topic_slug": "diamond-spending-priority",
        "title": "Optimal Diamond Allocation: VIP Level vs. Direct Resource Purchases",
        "content": (
            "For Free-to-Play and Budget-Conscious players, spending Diamonds to reach key VIP milestones "
            "(unlocking permanent daily UR shards and construction/research speed buffs) provides higher "
            "compounding ROI than buying raw resources or standard speed-ups from the shop. High-budget "
            "players can additionally purchase discounted VIP weekly packs and limited event stamina."
        ),
        "evidence_tier": EvidenceTier.TESTED_STRATEGY,
        "season_tag": "All",
        "game_version": "1.0",
        "source_reference": "Community Progression Benchmark Log",
    },
    {
        "topic_slug": "hq-rush-vs-maxing",
        "title": "HQ Rush Strategy vs. Maxing All Buildings Per Tier",
        "content": (
            "Rushing Headquarters (HQ) prerequisites unlocks higher-tier troops, larger march capacity, "
            "and scaled chest rewards from events. Upgrading non-prerequisite resource buildings past "
            "level 15 before reaching key HQ breakpoints slows combat power progression. Pause rushing "
            "only when tech research or hero gear falls behind server PvP averages."
        ),
        "evidence_tier": EvidenceTier.TESTED_STRATEGY,
        "season_tag": "Pre-Season & Season 1",
        "game_version": "1.0",
        "source_reference": "Multi-Server Progression Analysis",
    },
    {
        "topic_slug": "rumored-lucky-pull-timing",
        "title": "Unverified Rumor: Pulling Hero Recruitment Tickets at Server Reset",
        "content": (
            "Some players claim pulling 10x hero recruitment tickets immediately after daily server reset "
            "increases UR drop rates. Drop rate tables are fixed server-side per banner; there is no "
            "verified evidence that pull timing alters RNG probability. Only wait if a Recruitment Event "
            "grants milestone points for ticket usage."
        ),
        "evidence_tier": EvidenceTier.UNVERIFIED_CLAIM,
        "season_tag": "All",
        "game_version": "1.0",
        "source_reference": "Published Gacha Probability Disclosure",
    },
]

def run_ingestion():
    init_db()
    db = SessionLocal()
    try:
        for item in INITIAL_GLOSSARY:
            exists = db.query(GlossaryTerm).filter_by(term_key=item["term_key"]).first()
            if not exists:
                db.add(GlossaryTerm(**item))

        for entry in INITIAL_KNOWLEDGE:
            exists = db.query(KnowledgeEntry).filter_by(topic_slug=entry["topic_slug"]).first()
            if not exists:
                vector = embed_text(f"{entry['title']}\n{entry['content']}")
                db.add(KnowledgeEntry(**entry, embedding=vector))

        db.commit()
        print(f"Ingested {len(INITIAL_GLOSSARY)} glossary terms and {len(INITIAL_KNOWLEDGE)} knowledge entries!")
    finally:
        db.close()

if __name__ == "__main__":
    run_ingestion()
