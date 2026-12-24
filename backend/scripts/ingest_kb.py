import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from sqlalchemy import text
from app.db.session import SessionLocal, engine, init_db
from app.models.domain import KnowledgeEntry, GlossaryTerm, EvidenceTier
from app.services.embeddings import embed_text

LAST_WAR_GLOSSARY = [
    {"term_key": "building_hq", "category": "building", "en": "Headquarters (HQ)", "es": "Cuartel General (CG)", "pt": "Quartel-General (QG)", "ko": "본부 (HQ)"},
    {"term_key": "hero_kimberly", "category": "hero", "en": "Kimberly", "es": "Kimberly", "pt": "Kimberly", "ko": "킴벌리"},
    {"term_key": "hero_murphy", "category": "hero", "en": "Murphy", "es": "Murphy", "pt": "Murphy", "ko": "머피"},
    {"term_key": "hero_williams", "category": "hero", "en": "Williams", "es": "Williams", "pt": "Williams", "ko": "윌리엄스"},
    {"term_key": "hero_marshall", "category": "hero", "en": "Marshall", "es": "Marshall", "pt": "Marshall", "ko": "마샬"},
    {"term_key": "hero_dva", "category": "hero", "en": "DVA", "es": "DVA", "pt": "DVA", "ko": "DVA"},
    {"term_key": "hero_tesla", "category": "hero", "en": "Tesla", "es": "Tesla", "pt": "Tesla", "ko": "테슬라"},
    {"term_key": "event_vs_duel", "category": "event", "en": "Alliance Duel (VS)", "es": "Duelo de Alianzas (VS)", "pt": "Duelo de Alianzas (VS)", "ko": "연맹 대결 (VS)"},
    {"term_key": "event_arms_race", "category": "event", "en": "Arms Race", "es": "Carrera Armamentista", "pt": "Corrida Armamentista", "ko": "군비 경쟁"},
    {"term_key": "item_ur_shard", "category": "item", "en": "UR Hero Shard", "es": "Fragmento de Héroe UR", "pt": "Fragmento de Herói UR", "ko": "UR 영웅 조각"},
    {"term_key": "item_valor_badge", "category": "item", "en": "Valor Badge", "es": "Insignia de Valor", "pt": "Insígnia de Valor", "ko": "용맹 훈장"},
    {"term_key": "tech_special_forces", "category": "tech", "en": "Special Forces (T10 Troops)", "es": "Fuerzas Especiales (Tropas T10)", "pt": "Forças Especiais (Tropas T10)", "ko": "특수 부대 (T10 병종)"},
]

LAST_WAR_KNOWLEDGE = [
    {
        "topic_slug": "last-war-vs-duel-schedule",
        "title": "Last War Alliance Duel (VS) 6-Day Optimal Resource Timing",
        "content": (
            "In Last War: Survival, Alliance Duel (VS) awards points strictly by daily theme: "
            "Day 1 (Radar Training — save radar tasks from Sunday), Day 2 (Base Expansion — building upgrades & construction speed-ups), "
            "Day 3 (Age of Science — tech research & Valor Badges), Day 4 (Train Heroes — Hero EXP, UR Hero Shards, skill medals, recruitment tickets), "
            "Day 5 (Total Mobilization — troop training & remaining speed-ups), Day 6 (Enemy Buster — PvP & healing). "
            "Never spend UR Hero Shards on Day 1–3 or construction speed-ups outside Day 2 unless an Arms Race window requires a small top-off."
        ),
        "evidence_tier": EvidenceTier.VERIFIED_MECHANIC,
        "season_tag": "All",
        "game_version": "Latest",
        "source_reference": "Last War In-Game VS Alliance Duel Rules",
    },
    {
        "topic_slug": "last-war-squad-synergy-tank-air",
        "title": "Last War Squad 1 Composition: 5-Tank Synergy & Kimberly Carry Priority",
        "content": (
            "Running 5 heroes of the same troop type grants a +20% HP, Attack, and Defense squad buff. "
            "For Free-to-Play and Budget-Conscious players in Pre-Season and Season 1, a pure Tank Squad 1 "
            "(Murphy + Williams front row; Kimberly + Marshall + Stetmann/Mason back row) is optimal. "
            "Prioritize pushing Kimberly to 4-star and 5-star first with Universal UR Hero Shards before spreading shards to supports. "
            "Higher-budget players often pivot to a 5-Aircraft squad (DVA, Carlie, Lucius, Morrison, Schuyler) to counter Tank squads in PvP."
        ),
        "evidence_tier": EvidenceTier.TESTED_STRATEGY,
        "season_tag": "Pre-Season & Season 1",
        "game_version": "Latest",
        "source_reference": "Last War Troop Type Bonus & PvP Counter Matrix",
    },
    {
        "topic_slug": "last-war-hq30-t10-bottleneck",
        "title": "HQ 30 Rush & Special Forces T10 Gold/Valor Badge Bottleneck",
        "content": (
            "Rushing Headquarters (HQ) toward HQ 27 (T9 troops) and HQ 30 unlocks level-tied resource chests and higher troop tiers. "
            "However, unlocking T10 troops in the Special Forces tech tree requires massive amounts of Gold and Valor Badges "
            "for the bottom 4 nodes (Morale, Protection, HP, Attack to Lv.10). "
            "Avoid wasting Gold on non-prerequisite buildings after HQ 24, and prioritize Alliance Duel research tech first to double VS chest rewards."
        ),
        "evidence_tier": EvidenceTier.VERIFIED_MECHANIC,
        "season_tag": "All",
        "game_version": "Latest",
        "source_reference": "Last War Tech Tree & HQ Prerequisite Table",
    },
    {
        "topic_slug": "last-war-diamond-vip-priority",
        "title": "Diamond Spending Priority: VIP 10/11/12 vs. Shop Traps",
        "content": (
            "In Last War, spending Diamonds to reach VIP 10 (1 daily Universal UR Shard), VIP 11, and VIP 12 (2 daily UR Shards) "
            "and buying out the VIP Shop weekly discounts (UR Shards, speed-ups, stamina) is the highest-ROI use of Diamonds. "
            "Avoid spending Diamonds on raw Food/Iron/Gold packs or full-price speed-ups in the regular store."
        ),
        "evidence_tier": EvidenceTier.TESTED_STRATEGY,
        "season_tag": "All",
        "game_version": "Latest",
        "source_reference": "Last War VIP Tier Perks & Weekly Shop Analysis",
    },
    {
        "topic_slug": "last-war-season1-virus-resistance",
        "title": "Season 1 Crimson Plague: Virus Resistance & Protein Farm Priority",
        "content": (
            "During Season 1, capturing higher-level cities and mutated zombies is gated by Virus Resistance rather than raw squad power. "
            "Upgrading Protein Farms and the Virus Research Institute takes priority over standard base buildings early in Season 1, "
            "as insufficient Virus Resistance applies a heavy damage penalty regardless of troop tier."
        ),
        "evidence_tier": EvidenceTier.VERIFIED_MECHANIC,
        "season_tag": "Season 1",
        "game_version": "Season 1",
        "source_reference": "Last War Season 1 Crimson Plague Mechanics",
    },
    {
        "topic_slug": "last-war-rumored-recruitment-reset",
        "title": "Unverified Rumor: Saving Hero Recruitment Tickets for Server Reset RNG",
        "content": (
            "Community chat sometimes claims pulling 10x Hero Recruitment Tickets right at daily reset increases UR hero odds. "
            "Gacha rates are fixed server-side; pull timing has zero verified effect on drop rates. "
            "Only hold Hero Recruitment Tickets until Day 4 (Train Heroes) of Alliance Duel (VS) to earn VS milestone points."
        ),
        "evidence_tier": EvidenceTier.UNVERIFIED_CLAIM,
        "season_tag": "All",
        "game_version": "Latest",
        "source_reference": "Last War Tavern Probability Disclosure",
    },
]

def run_ingestion():
    init_db()
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM knowledge_entries")); conn.execute(text("DELETE FROM glossary_terms"))
    db = SessionLocal()
    try:
        for item in LAST_WAR_GLOSSARY:
            db.add(GlossaryTerm(**item))
        for entry in LAST_WAR_KNOWLEDGE:
            vector = embed_text(f"{entry['title']}\n{entry['content']}")
            db.add(KnowledgeEntry(**entry, embedding=vector))
        db.commit()
        print(f"Ingested {len(LAST_WAR_GLOSSARY)} Last War glossary terms and {len(LAST_WAR_KNOWLEDGE)} Last War knowledge entries!")
    finally:
        db.close()

if __name__ == "__main__":
    run_ingestion()
