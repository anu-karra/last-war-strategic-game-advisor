import json
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[1]))
from app.main import app

client = TestClient(app)

def single_request(idx: int) -> tuple[int, float]:
    t0 = time.perf_counter()
    resp = client.post(
        "/api/v1/advise",
        data={
            "question": f"How should I prioritize Kimberly and HQ 30 upgrades in Last War? (req {idx})",
            "language": ["en", "es", "pt", "ko"][idx % 4],
            "spending_tier": "free_to_play",
            "season_tag": "All",
        },
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000
    return resp.status_code, elapsed_ms

def run_benchmark(total_requests: int = 32, concurrency: int = 8):
    single_request(0)
    t_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        results = list(pool.map(single_request, range(1, total_requests + 1)))
    total_sec = time.perf_counter() - t_start

    statuses = [r[0] for r in results]
    latencies = sorted(r[1] for r in results)
    summary = {
        "total_requests": total_requests,
        "concurrency": concurrency,
        "success_count": sum(1 for s in statuses if s == 200),
        "total_duration_sec": round(total_sec, 3),
        "throughput_rps": round(total_requests / total_sec, 2),
        "latency_p50_ms": round(statistics.median(latencies), 2),
        "latency_p95_ms": round(latencies[int(0.95 * len(latencies)) - 1], 2),
        "latency_max_ms": round(max(latencies), 2),
    }
    out_path = Path(__file__).resolve().parents[2] / "docs" / "benchmark-results.json"
    out_path.write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    run_benchmark()
