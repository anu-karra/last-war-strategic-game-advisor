const { useState, useEffect } = React;

type Lang = "en" | "es" | "pt" | "ko";
type Tier = "free_to_play" | "budget_conscious" | "high_budget";

interface EvidenceItem {
  topic_slug: string;
  title: string;
  evidence_tier: string;
  season_tag: string;
  source_reference?: string;
}

interface AdviceResponse {
  language: Lang;
  screenshot_observations?: string | null;
  recommended_action: string;
  reasoning: string;
  what_to_avoid: string[];
  does_waiting_help: string;
  longer_term_implications: {
    free_to_play: string;
    budget_conscious: string;
    high_budget: string;
  };
  missing_information: string[];
  evidence_used: EvidenceItem[];
  confidence_note: string;
}

const UI_COPY: Record<Lang, { title: string; subtitle: string; placeholder: string; askBtn: string; loading: string; tabAdvisor: string; tabAdmin: string }> = {
  en: {
    title: "Last War: Strategic Advisor",
    subtitle: "Evidence-graded decision engine for Alliance Duel (VS), Heroes & HQ progression",
    placeholder: "e.g., Should I spend my UR Hero Shards and Universal Speed-ups today or wait?",
    askBtn: "Get Strategic Decision",
    loading: "Analyzing strategy & evidence...",
    tabAdvisor: "Player Advisor",
    tabAdmin: "Admin Knowledge Base",
  },
  es: {
    title: "Last War: Asesor Estratégico",
    subtitle: "Motor de decisiones con evidencia verificada para Duelo de Alianzas (VS) y Héroes",
    placeholder: "ej., ¿Debo gastar mis Fragmentos UR y Aceleradores hoy o esperar al Duelo de Alianzas?",
    askBtn: "Obtener Decisión Estratégica",
    loading: "Analizando estrategia y evidencia...",
    tabAdvisor: "Asesor de Jugador",
    tabAdmin: "Base de Conocimiento",
  },
  pt: {
    title: "Last War: Consultor Estratégico",
    subtitle: "Motor de decisão com evidências verificadas para Duelo de Alianzas (VS) e Heróis",
    placeholder: "ex., Devo gastar meus Fragmentos UR e Aceleradores hoje ou esperar o Duelo de Alianzas?",
    askBtn: "Obter Decisão Estratégica",
    loading: "Analisando estratégia e evidências...",
    tabAdvisor: "Consultor do Jogador",
    tabAdmin: "Base de Conhecimento",
  },
  ko: {
    title: "라스트 워: 전략 어드바이저",
    subtitle: "연맹 대결 (VS), 영웅 육성 및 본부(HQ) 성장을 위한 검증 기반 의사결정 AI",
    placeholder: "예: 오늘 UR 영웅 조각과 범용 가속을 쓸까요, 아니면 연맹 대결까지 기다릴까요?",
    askBtn: "전략 분석 받기",
    loading: "전략 및 검증 데이터 분석 중...",
    tabAdvisor: "플레이어 어드바이저",
    tabAdmin: "지식 베이스 관리",
  },
};

const TIER_BADGES: Record<string, string> = {
  verified_mechanic: "bg-emerald-500/20 text-emerald-300 border-emerald-500/40",
  tested_strategy: "bg-sky-500/20 text-sky-300 border-sky-500/40",
  emerging_hypothesis: "bg-amber-500/20 text-amber-300 border-amber-500/40",
  unverified_claim: "bg-rose-500/20 text-rose-300 border-rose-500/40",
};

function App() {
  const [tab, setTab] = useState<"advisor" | "admin">("advisor");
  const [lang, setLang] = useState<Lang>("en");
  const [tier, setTier] = useState<Tier>("free_to_play");
  const [season, setSeason] = useState<string>("All");
  const [question, setQuestion] = useState<string>("");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [advice, setAdvice] = useState<AdviceResponse | null>(null);
  const [kbList, setKbList] = useState<any[]>([]);

  const t = UI_COPY[lang];

  useEffect(() => {
    if (tab === "admin") {
      fetch("/api/v1/admin/knowledge").then((r) => r.json()).then(setKbList).catch(() => {});
    }
  }, [tab]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setAdvice(null);
    const fd = new FormData();
    fd.append("question", question);
    fd.append("language", lang);
    fd.append("spending_tier", tier);
    fd.append("season_tag", season);
    if (file) fd.append("screenshot", file);

    try {
      const res = await fetch("/api/v1/advise", { method: "POST", body: fd });
      const data = await res.json();
      setAdvice(data);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-6">
      <header className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-b border-slate-800 pb-4 mb-6">
        <div>
          <h1 className="text-xl font-bold text-amber-400">{t.title}</h1>
          <p className="text-xs text-slate-400 mt-0.5">{t.subtitle}</p>
        </div>
        <div className="flex gap-1.5">
          {(["en", "es", "pt", "ko"] as Lang[]).map((code) => (
            <button
              key={code}
              onClick={() => setLang(code)}
              className={`px-2.5 py-1 rounded text-xs font-semibold uppercase ${
                lang === code ? "bg-amber-500 text-slate-950" : "bg-slate-800 text-slate-300 hover:bg-slate-700"
              }`}
            >
              {code}
            </button>
          ))}
        </div>
      </header>

      <nav className="flex gap-2 mb-6">
        <button
          onClick={() => setTab("advisor")}
          className={`px-3 py-1.5 rounded-lg text-sm font-medium ${tab === "advisor" ? "bg-slate-800 text-amber-400 border border-amber-500/40" : "text-slate-400"}`}
        >
          {t.tabAdvisor}
        </button>
        <button
          onClick={() => setTab("admin")}
          className={`px-3 py-1.5 rounded-lg text-sm font-medium ${tab === "admin" ? "bg-slate-800 text-amber-400 border border-amber-500/40" : "text-slate-400"}`}
        >
          {t.tabAdmin}
        </button>
      </nav>

      {tab === "advisor" ? (
        <>
          <form onSubmit={handleSubmit} className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-slate-400 mb-1">Spending Pathway</label>
                <select
                  value={tier}
                  onChange={(e) => setTier(e.target.value as Tier)}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm"
                >
                  <option value="free_to_play">Free-to-Play (F2P)</option>
                  <option value="budget_conscious">Budget-Conscious (Passes / VIP)</option>
                  <option value="high_budget">High-Budget (Efficiency Optimizer)</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-slate-400 mb-1">Server / Season Context</label>
                <select
                  value={season}
                  onChange={(e) => setSeason(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm"
                >
                  <option value="All">All Seasons</option>
                  <option value="Pre-Season & Season 1">Pre-Season &amp; Season 1</option>
                  <option value="Season 1">Season 1 (Crimson Plague)</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs text-slate-400 mb-1">Strategic Question</label>
              <textarea
                rows={3}
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder={t.placeholder}
                className="w-full bg-slate-950 border border-slate-700 rounded-lg p-3 text-sm focus:outline-none focus:border-amber-500"
              />
            </div>

            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <label className="text-xs text-slate-300 cursor-pointer bg-slate-800 hover:bg-slate-700 px-3 py-2 rounded-lg border border-slate-700">
                {file ? `Attached: ${file.name}` : "Attach Game Screenshot (Optional)"}
                <input
                  type="file"
                  accept="image/png,image/jpeg,image/webp"
                  className="hidden"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                />
              </label>
              <button
                type="submit"
                disabled={loading}
                className="bg-amber-500 hover:bg-amber-400 disabled:opacity-50 text-slate-950 font-semibold px-5 py-2 rounded-lg text-sm"
              >
                {loading ? t.loading : t.askBtn}
              </button>
            </div>
          </form>

          {advice && (
            <div className="mt-6 space-y-4">
              <div className="bg-slate-900 border border-amber-500/40 rounded-xl p-4">
                <div className="text-xs uppercase tracking-wider text-amber-400 font-semibold mb-1">1. Recommended Action</div>
                <p className="text-base font-medium text-white">{advice.recommended_action}</p>
                {advice.screenshot_observations && (
                  <p className="text-xs text-emerald-300 mt-2 bg-emerald-950/40 px-2.5 py-1.5 rounded">{advice.screenshot_observations}</p>
                )}
              </div>

              <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
                <div className="text-xs uppercase tracking-wider text-slate-400 font-semibold mb-1">2. Reasoning &amp; Timing</div>
                <p className="text-sm text-slate-200 leading-relaxed">{advice.reasoning}</p>
                <div className="mt-3 pt-3 border-t border-slate-800">
                  <span className="text-xs font-semibold text-sky-400">Does Waiting Help? </span>
                  <span className="text-sm text-slate-200">{advice.does_waiting_help}</span>
                </div>
              </div>

              <div className="bg-slate-900 border border-rose-500/30 rounded-xl p-4">
                <div className="text-xs uppercase tracking-wider text-rose-400 font-semibold mb-2">3. What to Avoid</div>
                <ul className="list-disc list-inside space-y-1 text-sm text-slate-200">
                  {advice.what_to_avoid.map((item, idx) => <li key={idx}>{item}</li>)}
                </ul>
              </div>

              <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
                <div className="text-xs uppercase tracking-wider text-slate-400 font-semibold mb-2">4. Long-Term Implications by Pathway</div>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
                  <div className="bg-slate-950 p-3 rounded-lg border border-slate-800">
                    <div className="font-semibold text-emerald-400 mb-1">Free-to-Play</div>
                    <p className="text-slate-300">{advice.longer_term_implications.free_to_play}</p>
                  </div>
                  <div className="bg-slate-950 p-3 rounded-lg border border-slate-800">
                    <div className="font-semibold text-sky-400 mb-1">Budget-Conscious</div>
                    <p className="text-slate-300">{advice.longer_term_implications.budget_conscious}</p>
                  </div>
                  <div className="bg-slate-950 p-3 rounded-lg border border-slate-800">
                    <div className="font-semibold text-amber-400 mb-1">High-Budget</div>
                    <p className="text-slate-300">{advice.longer_term_implications.high_budget}</p>
                  </div>
                </div>
              </div>

              <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
                <div className="text-xs uppercase tracking-wider text-slate-400 font-semibold mb-2">5. Missing Context to Clarify</div>
                <ul className="list-disc list-inside space-y-1 text-xs text-slate-300">
                  {advice.missing_information.map((q, idx) => <li key={idx}>{q}</li>)}
                </ul>
              </div>

              <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
                <div className="text-xs uppercase tracking-wider text-slate-400 font-semibold mb-2">6. Evidence &amp; Reliability</div>
                <div className="space-y-2">
                  {advice.evidence_used.map((ev, idx) => (
                    <div key={idx} className="flex flex-wrap items-center justify-between gap-2 bg-slate-950 p-2.5 rounded-lg border border-slate-800 text-xs">
                      <div>
                        <span className="font-semibold text-slate-200">{ev.title}</span>
                        <span className="text-slate-500 ml-2">({ev.season_tag})</span>
                      </div>
                      <span className={`px-2 py-0.5 rounded border text-[11px] font-medium ${TIER_BADGES[ev.evidence_tier] || "bg-slate-800"}`}>
                        {ev.evidence_tier}
                      </span>
                    </div>
                  ))}
                </div>
                <p className="text-[11px] text-slate-400 mt-2">{advice.confidence_note}</p>
              </div>
            </div>
          )}
        </>
      ) : (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-3">
          <h2 className="text-sm font-semibold text-amber-400">Versioned Knowledge Base Entries ({kbList.length})</h2>
          {kbList.map((item) => (
            <div key={item.id} className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs space-y-1">
              <div className="flex items-center justify-between gap-2">
                <span className="font-semibold text-slate-100">{item.title}</span>
                <span className={`px-2 py-0.5 rounded border ${TIER_BADGES[item.evidence_tier] || ""}`}>{item.evidence_tier}</span>
              </div>
              <p className="text-slate-400">{item.content}</p>
              <div className="text-slate-500">Season: {item.season_tag} | Source: {item.source_reference || "N/A"}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")!).render(<App />);
