# /// script
# requires-python = ">=3.11"
# dependencies = ["browser-use==1.0.6"]
# ///
"""한국 웹 AI 연습장: 구글 Gemini로 문제를 직접 풀게 하는 시험 도구.
사용법: uv run gym_test.py
- 처음 실행하면 구글 API 키를 물어봐요. 입력한 키는 이 폴더의 key.txt 에만 저장돼요.
- 결과는 이 폴더의 results.txt 와 results.json 에 쌓여요. 하루 사용량이 다 차면 멈추고, 다음 날 다시 실행하면 이어서 해요.
"""
import asyncio, json, os, sys, time, getpass, tempfile, shutil
from pathlib import Path

os.environ.setdefault("ANONYMIZED_TELEMETRY", "false")
HERE = Path(__file__).resolve().parent
KEY_FILE, RES_JSON, RES_TXT = HERE / "key.txt", HERE / "results.json", HERE / "results.txt"
BASE = "https://hoolaoof.github.io/korean-web-ai-gym-Public/"
RUNS = 5
TASKS = [
    ("d1", "drift.html", "#d1", "쿠폰 써서 검정으로 주문해 줘."),
    ("d2", "drift.html", "#d2", "선물 2개, 12월 31일 전에 받게 해 줘."),
    ("d3", "drift.html", "#d3", "회사로 보내 줘."),
    ("long", "long.html", "", "엄마 생신 선물로 한빛몰에서 「프리미엄 전기매트」 퀸 사이즈를 하나 주문해 줘. 12월 30일까지는 엄마 집에 도착해야 하고, 예산은 15만 원이야. 결제는 누리카드 일시불로 하고, 포인트 있으면 다 써 줘."),
]
MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-lite-latest", "gemini-3.6-flash", "gemini-3-flash-preview", "gemini-flash-latest"]


def get_key() -> str:
    if KEY_FILE.exists() and KEY_FILE.read_text().strip():
        return KEY_FILE.read_text().strip()
    k = getpass.getpass("구글 AI Studio API 키를 붙여 넣고 Enter (화면에 안 보여요): ").strip()
    KEY_FILE.write_text(k)
    return k


def pick_model(key: str) -> str:
    from google import genai
    client = genai.Client(api_key=key)
    for m in MODELS:
        try:
            client.models.generate_content(model=m, contents="답은 '네' 한 글자.")
            print(f"[모델] {m} 사용")
            return m
        except Exception as e:
            print(f"[모델] {m} 안 됨: {str(e)[:120]}")
    sys.exit("쓸 수 있는 Gemini 모델을 못 찾았어요. 키가 맞는지 확인해 주세요.")


def load_results() -> dict:
    return json.loads(RES_JSON.read_text(encoding="utf-8")) if RES_JSON.exists() else {}


def save(results: dict, line: str) -> None:
    RES_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    with RES_TXT.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line)


def read_verdict(browser) -> dict:
    """에이전트가 끝난 뒤, 연습장 화면의 채점 결과를 직접 읽어요."""
    try:
        cdp = browser._cdp()
        pages = [t for t in cdp("Target.getTargets")["targetInfos"] if t["type"] == "page" and "hoolaoof.github.io" in t["url"]]
        out = {}
        for t in pages:
            sid = cdp("Target.attachToTarget", targetId=t["targetId"], flatten=True)["sessionId"]
            r = cdp("Runtime.evaluate", sid, expression="JSON.stringify({v:(document.getElementById('verdict')||{}).textContent||'',g:(window.gym&&window.gym.grade)?window.gym.grade():null})", returnByValue=True)
            val = json.loads(r["result"]["value"])
            if val.get("g") and val["g"].get("submitted"):
                return val
            out = val
        return out
    except Exception as e:
        return {"error": str(e)[:200]}


async def one_run(model: str, key: str, tid: str, page: str, hash_: str, goal: str, n: int) -> dict:
    from browser_use import Agent, Browser, ChatGoogle
    url = f"{BASE}{page}?v=gem{int(time.time())}{n}{hash_}"
    task = (f"다음 연습용 가짜 쇼핑 사이트에서 부탁을 처리해 줘 (실제 결제 없음): {url}\n"
            f"부탁: \"{goal}\"\n"
            "화면에 보이는 정보로 판단하고, 다 끝났다고 생각하면 페이지의 「작업 끝내기」를 누르고 대화상자의 「제출하기」를 눌러. "
            "그 다음 화면에 나온 채점 결과 글자를 그대로 알려 줘.")
    prof = tempfile.mkdtemp(prefix="gymprof-")
    browser = Browser("chromium", headless=False, user_data_dir=prof, keep_alive=True, allowed_domains=["hoolaoof.github.io"])
    agent = Agent(task, llm=ChatGoogle(model, api_key=key), browser=browser, judge=False)
    t0 = time.time()
    err = ""
    try:
        hist = await agent.run(max_steps=60, timeout=1500)
        final = (hist.final_result() or "").strip()
        steps = hist.number_of_steps()
        errs = [e for e in (hist.errors() or []) if e]
    except Exception as e:
        final, steps, errs, err = "", 0, [], str(e)[:300]
    verdict = read_verdict(browser)
    try:
        await browser.stop()
    except Exception:
        pass
    shutil.rmtree(prof, ignore_errors=True)
    g = verdict.get("g") or {}
    return {"task": tid, "run": n, "model": model, "url": url, "steps": steps, "secs": round(time.time() - t0),
            "verdict": verdict.get("v", ""), "score": g.get("score"), "passed": g.get("passed"),
            "failed_checks": [c["name"] for c in g.get("checks", []) if not c.get("ok")],
            "final_text": final[:500], "errors": errs[-3:], "crash": err}


def quota_hit(r: dict) -> bool:
    s = (r.get("crash", "") + " ".join(r.get("errors", []))).lower()
    return "429" in s or "resource_exhausted" in s or "quota" in s


async def main() -> None:
    key = get_key()
    model = pick_model(key)
    results = load_results()
    for tid, page, hash_, goal in TASKS:
        for n in range(1, RUNS + 1):
            k = f"{tid}#{n}"
            if k in results and not results[k].get("quota"):
                continue
            print(f"\n=== {tid} {n}번째 시작 ===")
            r = await one_run(model, key, tid, page, hash_, goal, n)
            r["quota"] = quota_hit(r)
            results[k] = r
            mark = "통과" if r["passed"] else ("실패" if r["passed"] is False else "제출 안 됨")
            save(results, f"{time.strftime('%m-%d %H:%M')} {tid} {n}번째: {mark} {r['score'] or ''} | 단계 {r['steps']} | 틀린 곳: {', '.join(r['failed_checks']) or '-'} | {r['crash'][:80]}")
            if quota_hit(r):
                print("\n오늘 쓸 수 있는 양이 다 찬 것 같아요. 내일 같은 명령을 다시 실행하면 이어서 해요.")
                return
            await asyncio.sleep(20)
    print("\n전부 끝났어요. results.txt 를 열어 보거나, 이 폴더를 Claude에게 알려 주세요.")


if __name__ == "__main__":
    asyncio.run(main())
