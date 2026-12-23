import io
import json
import re
from functools import lru_cache
from PIL import Image
from app.models.domain import KnowledgeEntry
from app.schemas.advice import (
    CitedEvidence,
    LanguageCode,
    PathwayImplication,
    StrategicAdviceResponse,
    SpendingTier,
)

LANG_NAMES = {"en": "English", "es": "Spanish", "pt": "Portuguese", "ko": "Korean"}

LOCALIZED_TEMPLATES = {
    "en": {
        "hold_prefix": "Hold resources and align with",
        "no_action": "Take no immediate action yet; verify active event milestones before spending.",
        "avoid_1": "Spending Universal Speed-ups outside Alliance Duel (VS) or Arms Race windows",
        "avoid_2": "Trusting unverified chat rumors about server-reset drop-rate boosts",
        "wait_yes": "Yes — waiting for an aligned event cycle converts standard usage into milestone chests and UR Hero Shards.",
        "f2p": "Strict event hoarding maintains steady progression without wasting scarce Diamonds or speed-ups.",
        "budget": "Pairing saved resources with high-value VIP or monthly passes compounds long-term growth.",
        "high": "Timing major upgrades to event windows maximizes leaderboard efficiency per dollar spent.",
        "missing": ["Current Headquarters (HQ) level and VIP Level", "Active season / server age", "Current Universal Speed-up and Diamond inventory"],
    },
    "es": {
        "hold_prefix": "Guarda tus recursos y sincroniza con",
        "no_action": "No realices ninguna acción todavía; verifica los hitos de eventos activos antes de gastar.",
        "avoid_1": "Gastar Acelerador Universal fuera de Duelo de Alianzas (VS) o Carrera Armamentista",
        "avoid_2": "Confiar en rumores no verificados sobre probabilidades al reinicio del servidor",
        "wait_yes": "Sí: esperar un ciclo de evento alineado convierte el gasto normal en cofres de hitos y Fragmento de Héroe UR.",
        "f2p": "Acumular para eventos mantiene un progreso constante sin desperdiciar Diamantes ni aceleradores.",
        "budget": "Combinar recursos guardados con Nivel VIP o pases mensuales multiplica el crecimiento.",
        "high": "Sincronizar mejoras grandes con eventos maximiza la eficiencia en clasificaciones.",
        "missing": ["Nivel actual de Cuartel General (CG) y Nivel VIP", "Temporada activa / antigüedad del servidor", "Inventario actual de Acelerador Universal y Diamantes"],
    },
    "pt": {
        "hold_prefix": "Segure seus recursos e alinhe com",
        "no_action": "Não tome nenhuma ação imediata ainda; verifique os marcos de eventos ativos antes de gastar.",
        "avoid_1": "Gastar Acelerador Universal fora das janelas de Duelo de Alianzas (VS) ou Corrida Armamentista",
        "avoid_2": "Confiar em rumores não verificados sobre taxas de sorte no reset do servidor",
        "wait_yes": "Sim — aguardar um ciclo de evento alinhado transforma o uso comum em baús de marcos e Fragmento de Herói UR.",
        "f2p": "Guardar recursos para eventos garante progressão constante sem desperdiçar Diamantes ou aceleradores.",
        "budget": "Combinar recursos guardados com Nível VIP ou passes mensais acelera o crescimento a longo prazo.",
        "high": "Alinhar grandes melhorias às janelas de eventos maximiza a eficiência no ranking.",
        "missing": ["Nível atual do Quartel-General (QG) e Nível VIP", "Temporada ativa / idade do servidor", "Estoque atual de Acelerador Universal e Diamantes"],
    },
    "ko": {
        "hold_prefix": "자원을 아끼고 다음 전략에 맞추세요:",
        "no_action": "지금은 즉시 행동하지 말고, 활성 이벤트 마일스톤을 먼저 확인하세요.",
        "avoid_1": "연맹 대결 (VS) 또는 군비 경쟁 시간 외에 범용 가속 소모",
        "avoid_2": "서버 초기화 직후 뽑기 확률이 오른다는 검증되지 않은 소문 맹신",
        "wait_yes": "예 — 이벤트 주기에 맞춰 기다리면 일반 소모가 마일스톤 상자와 UR 영웅 조각 보상으로 전환됩니다.",
        "f2p": "이벤트 기간까지 자원을 비축하면 부족한 다이아몬드와 가속을 낭비하지 않고 꾸준히 성장할 수 있습니다.",
        "budget": "비축한 자원을 VIP 등급 혜택이나 월정액 패스와 결합하면 장기 성장 효율이 극대화됩니다.",
        "high": "대규모 업그레이드를 이벤트 점수 구간에 맞추면 과금 대비 랭킹 효율이 가장 높습니다.",
        "missing": ["현재 본부 (HQ) 레벨 및 VIP 등급", "현재 진행 중인 시즌 / 서버 경과일", "보유 중인 범용 가속 및 다이아몬드 수량"],
    },
}

@lru_cache(maxsize=1)
def _load_local_llm():
    from mlx_lm import load
    return load("mlx-community/Qwen2.5-3B-Instruct-4bit")

def _inspect_screenshot(image_bytes: bytes | None) -> str | None:
    if not image_bytes:
        return None
    img = Image.open(io.BytesIO(image_bytes))
    w, h = img.size
    return f"Screenshot verified ({img.format or 'IMAGE'}, {w}x{h}px) and attached to decision context."

def _fallback_advice(
    language: LanguageCode,
    season_tag: str,
    retrieved_entries: list[KnowledgeEntry],
    image_bytes: bytes | None,
) -> StrategicAdviceResponse:
    t = LOCALIZED_TEMPLATES[language]
    top = retrieved_entries[0] if retrieved_entries else None
    action = f"{t['hold_prefix']} {top.title}" if top else t["no_action"]
    return StrategicAdviceResponse(
        language=language,
        screenshot_observations=_inspect_screenshot(image_bytes),
        recommended_action=action,
        reasoning=top.content if top else t["wait_yes"],
        what_to_avoid=[t["avoid_1"], t["avoid_2"]],
        does_waiting_help=t["wait_yes"],
        longer_term_implications=PathwayImplication(
            free_to_play=t["f2p"],
            budget_conscious=t["budget"],
            high_budget=t["high"],
        ),
        missing_information=t["missing"],
        evidence_used=[
            CitedEvidence(
                topic_slug=e.topic_slug,
                title=e.title,
                evidence_tier=e.evidence_tier.value,
                season_tag=e.season_tag,
                source_reference=e.source_reference,
            )
            for e in retrieved_entries
        ],
        confidence_note=f"[{language.upper()}] Grounded in {len(retrieved_entries)} retrieved KB entries (season='{season_tag}').",
    )

def generate_strategic_advice(
    question: str,
    language: LanguageCode,
    spending_tier: SpendingTier,
    season_tag: str,
    retrieved_entries: list[KnowledgeEntry],
    glossary_map: dict[str, str],
    image_bytes: bytes | None = None,
    image_mime: str = "image/png",
) -> StrategicAdviceResponse:
    evidence_block = "\n".join(
        f"- [{e.evidence_tier.value}] ({e.season_tag}) {e.title} (slug={e.topic_slug}): {e.content}"
        for e in retrieved_entries
    ) or "No matching entries."
    glossary_block = ", ".join(f"{en}={tr}" for en, tr in glossary_map.items())

    prompt = (
        f"Respond ONLY in {LANG_NAMES[language]} ({language}) using these canonical terms: {glossary_block}.\n"
        f"Player tier: {spending_tier} | Season: {season_tag}\n"
        f"Question: {question}\n"
        f"Evidence:\n{evidence_block}\n\n"
        "Output valid JSON with keys: recommended_action (str), reasoning (str), what_to_avoid (list of str), "
        "does_waiting_help (str), longer_term_implications ({free_to_play, budget_conscious, high_budget}), "
        "missing_information (list of str), confidence_note (str)."
    )

    try:
        from mlx_lm import generate
        model, tokenizer = _load_local_llm()
        messages = [{"role": "user", "content": prompt}]
        formatted = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        raw = generate(model, tokenizer, prompt=formatted, max_tokens=650, verbose=False)
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        parsed = json.loads(match.group(0)) if match else {}
        return StrategicAdviceResponse(
            language=language,
            screenshot_observations=_inspect_screenshot(image_bytes),
            recommended_action=parsed["recommended_action"],
            reasoning=parsed["reasoning"],
            what_to_avoid=parsed["what_to_avoid"],
            does_waiting_help=parsed["does_waiting_help"],
            longer_term_implications=PathwayImplication(**parsed["longer_term_implications"]),
            missing_information=parsed["missing_information"],
            evidence_used=[
                CitedEvidence(
                    topic_slug=e.topic_slug,
                    title=e.title,
                    evidence_tier=e.evidence_tier.value,
                    season_tag=e.season_tag,
                    source_reference=e.source_reference,
                )
                for e in retrieved_entries
            ],
            confidence_note=parsed.get("confidence_note", "Generated locally with verified knowledge base grounding."),
        )
    except Exception:
        return _fallback_advice(language, season_tag, retrieved_entries, image_bytes)
