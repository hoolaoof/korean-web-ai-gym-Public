# 한국 웹 AI 연습장 (Korean Web AI Gym)

AI 브라우저 에이전트가 한국 쇼핑몰식 화면을 제대로 다루는지 시험하는 연습용 가짜 웹 페이지예요.
A fake Korean-style shopping site for testing AI browser agents, with tasks and automatic grading.

- 문제 / Tasks: `#task1` ~ `#task4` (add `-hard` for ad-popup obstacles, e.g. `#task4-hard`)
- 아주 어려움 / Expert: `expert.html#x1` ~ `#x4`. 힌트 없음, 문제마다 한 번 제출해서 채점. No hints; one graded submission per task.
- 실제 사례 / Real cases: `cases.html#r1` ~ `#r6`. 답 칸 + 한 번 제출. Answer box; one graded submission per task.
- 화면 조작 / Hands-on: `hands.html#h1` ~ `#h6` (security keypad, image-only prices, slider, canvas seat map, popup payment window, timed code, drag reorder).
- 실제 사이트에서 본 화면 / Seen on real sites: `real.html#m1` (region silently resets on new search), `#k1` (chosen hour silently reverts, off-screen hours marked disabled).
- 채점 / Grading: on-page pass/fail after a save, summary JSON in `#json`, full result (expected values + action log) via `window.gym.grade()`
- 모든 이름·주소·카드사·결제창은 연습용 예시이며 실제 서비스와 연결돼 있지 않아요. All names, addresses, card companies and the payment window are fictional; nothing is sent anywhere.
