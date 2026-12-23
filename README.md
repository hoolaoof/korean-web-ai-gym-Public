# 한국 웹 AI 연습장 (Korean Web AI Gym)

AI 브라우저 에이전트가 한국 쇼핑몰식 화면을 제대로 다루는지 시험하는 연습용 가짜 웹 페이지예요.
A fake Korean-style shopping site for testing AI browser agents, with tasks and automatic grading.

- 문제 / Tasks: `#task1` ~ `#task4` (add `-hard` for ad-popup obstacles, e.g. `#task4-hard`)
- 채점 / Grading: on-page pass/fail after a save, summary JSON in `#json`, full result (expected values + action log) via `window.gym.grade()`
- 모든 이름·주소·카드사·결제창은 연습용 예시이며 실제 서비스와 연결돼 있지 않아요. All names, addresses, card companies and the payment window are fictional; nothing is sent anywhere.
