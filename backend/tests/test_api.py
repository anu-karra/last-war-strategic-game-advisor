import io
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings

client = TestClient(app)

def test_health_check():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}

def test_advise_last_war_vs_duel_english():
    resp = client.post(
        "/api/v1/advise",
        data={
            "question": "Should I spend my UR Hero Shards and speedups today or wait for Alliance Duel?",
            "language": "en",
            "spending_tier": "free_to_play",
            "season_tag": "All",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["language"] == "en"
    assert len(body["what_to_avoid"]) >= 1
    assert "free_to_play" in body["longer_term_implications"]
    assert "budget_conscious" in body["longer_term_implications"]
    assert "high_budget" in body["longer_term_implications"]
    assert len(body["missing_information"]) >= 1
    assert len(body["evidence_used"]) >= 1

def test_advise_multilingual_korean():
    resp = client.post(
        "/api/v1/advise",
        data={
            "question": "범용 가속을 지금 쓸까요 아니면 연맹 대결까지 기다릴까요?",
            "language": "ko",
            "spending_tier": "budget_conscious",
            "season_tag": "All",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["language"] == "ko"
    assert body["recommended_action"]

def test_advise_with_screenshot_upload():
    img = Image.new("RGB", (120, 240), color=(30, 60, 120))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    resp = client.post(
        "/api/v1/advise",
        data={
            "question": "Should I upgrade Kimberly or Murphy first?",
            "language": "en",
            "spending_tier": "free_to_play",
            "season_tag": "Pre-Season & Season 1",
        },
        files={"screenshot": ("squad.png", buf, "image/png")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["screenshot_observations"] is not None
    assert "120x240px" in body["screenshot_observations"]

def test_admin_auth_and_glossary():
    unauth = client.post(
        "/api/v1/admin/knowledge",
        json={"topic_slug": "unauth-test", "title": "Test", "content": "Test"},
    )
    assert unauth.status_code in (401, 422)

    glossary_resp = client.get("/api/v1/admin/glossary")
    assert glossary_resp.status_code == 200
    terms = glossary_resp.json()
    assert any(t["en"] == "Kimberly" and t["ko"] == "킴벌리" for t in terms)
