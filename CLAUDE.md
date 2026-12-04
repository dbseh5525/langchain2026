# CLAUDE.md — 게임 패치노트 QA 슬랙 봇 (미니 프로젝트)

이 폴더는 대학 수업 미니 프로젝트입니다. **최종 제출: 2026-12-11 00:00 까지** (원래 12월 4일 3교시였으나 연장됨 — 12-03 사용자 공지). 사용자는 한국어로 대화하므로 한국어로 답하세요.

## 목표
슬랙에서 `@봇` 으로 롤·발로란트·메이플스토리 패치노트를 물으면, 직접 정리한 자료(`slack_bot/my_data/`)에서 찾아 📚 근거와 함께 스레드로 답하는 RAG 봇. 기준 코드는 `slack_bot/` (교수님 제공).

## 제출물 (교수님 기준)
- `README.md` 1~7번 (7번 = 테스트표 5문항, **틀린 답 1개 이상과 원인** 포함), `CONTEXT.md` (자료 목록: 출처·형식·분량)
- 캡처 3종: ① `python build_my_index.py --show` ② `python bot_graph.py --no-mcp` ③ 슬랙 대화(질문 3개 이상 + 📚 근거 + 같은 스레드 이어 묻기)
- 코드는 GitHub 링크로 제출. LangSmith 캡처는 요건에서 제외됨. MCP 도구 1개 이상은 권장(RAG 먼저 확인 후).

## 지켜야 할 규칙
- **`bot_graph.py`, `slack_agent_bot.py` 는 고치지 않는다.** 고칠 곳: `slack_bot/bot_config.py`, `slack_bot/my_data/`. (MCP 도구를 추가할 때만 `mcp_server.py`와 `bot_graph.py` 의 `ROUTES["도구"]` · `TOOL_SYSTEM` · `DANGEROUS` 수정 허용)
- `bot_config.py` 의 글자 안에 중괄호 `{ }` 금지 (프롬프트 틀이 변수로 읽음).
- **`.env` 는 읽거나 출력하거나 커밋하지 않는다.** 슬랙 토큰(`xoxb-`, `xapp-`)이 들어 있다. 빈 값만 있는 `.env.example` 만 저장소에 둔다.
- 패치노트 원문 전체를 저장소에 올리지 않는다 (저작권). `my_data` 는 항목별 요약·발췌, 항목당 500자 이내.
- 꾸며 낸 패치 내용이나 테스트 결과를 만들지 않는다. README 의 ⏳ 표시는 **실제로 실행한 결과**로만 채운다.

## 설계 결정
- 게임·패치 정보는 별도 메타데이터 필터가 없으므로 `my_data` 의 `## 게임 · 패치 · 카테고리 · 항목` 제목 텍스트에 넣는다 (제목이 청크 본문과 슬랙 📚 근거에 들어감).
- 모델은 `.env` 로 교체: `MODEL=exaone3.5:2.4b`(판단·답), `EMBED_MODEL=bge-m3`, `TOOL_MODEL=llama3.2:3b`. 수업 기본값은 `gemma3:4b` / `qwen3-embedding:0.6b`. 임베딩 모델을 바꾸면 `build_my_index.py` 재실행 필요.
- EXAONE 2.4B 가 분류·검색 평가의 JSON 출력을 못 하면 `MODEL=gemma3:4b` 로 되돌리고, 그 과정을 README 6번에 기록한다.
- 목표 환경 VRAM 8GB (README 3번의 계산을 `ollama ps` 로 실측해 맞출 것).

## 실행 순서 (slack_bot/ 에서)
```
python build_my_index.py --show      # 저장 없이 청크·metadata 확인
python build_my_index.py             # my_data/ → index_my/
python bot_graph.py --no-mcp         # 터미널 확인 (RAG 만)
python bot_graph.py                  # MCP 포함
python slack_agent_bot.py            # 슬랙 (이전에 켠 다른 봇은 끄기)
```

## 남은 일
0. ✅ (11-30) `faiss_io.py` · 공용 `requirements.txt` 를 저장소 맨 위에 둠 (`bot_graph.py` · `build_my_index.py` 가 상위 폴더에서 import). `venv/` 는 저장소 맨 위. Ollama 0.40.19 + 모델 3개 pull, `.env` 작성(토큰 포함) 완료 — 다른 PC 에서는 이 셋을 다시 해야 함
1. ✅ (12-03) `my_data/` 3개 파일 완성 — 공식 페이지를 읽어 요약. 롤 26.21~26.23 (협곡만, 61항목) · 발로란트 13.09~13.11 (15항목) · 메이플 1.2.420 · 1.2.421 (수치 바뀐 직업 + 주요 시스템, 22항목). `--show` = Document 101 · 청크 101 (최대 335자 → 모든 청크에 `##` 제목 포함). CONTEXT 자료 목록 채움.
   - 사용자에게 원문 대조를 부탁한 항목: 롤 26.22 쓰레쉬 R · 26.21 징크스 체력 · 26.23 아지르 사거리 · 도란의 활 / 발로란트 13.11 워든 연사 · 13.10 킬조이 포탑 / 메이플 라라 너울이는 강 · 다크나이트 비홀더 임팩트
   - 이어 묻기 테스트 후보 (두 패치에 걸친 항목): 발로란트 워든 (13.09 · 13.11), 메이플 윈드브레이커 볼텍스 스피어 (1.2.420 · 1.2.421), 롤 아지르 (26.21 · 26.23), 롤 멜 (26.22 · 26.23)
   - 한글 출력은 Git Bash 에서 깨짐 → 캡처는 PowerShell 에서
2. ✅ (12-04, 실습실 PC · RTX 3070 8GB · Ollama 0.32.14) 인덱스 생성 → `--no-mcp` 터미널 테스트 (EXAONE 분류 · JSON 정상, gemma3 로 안 되돌림) → 슬랙 테스트 완료. `bot_config.py` DEMO 를 아지르 · 워든 · 팬텀으로 바꿈. 슬랙 이어 묻기는 **스레드 답글**로 해야 함. ⏳ 캡처 3종은 사용자가 찍는 중
3. ✅ (12-04) README 2 · 3(VRAM 실측) · 5(자료 주소) · 6(틀린 답 4개) · 7(테스트표) 채움. 남은 ⏳: 3·6번 gemma3:4b 비교, 5번 새 폴더 clone 실행
4. 새 폴더에 clone 해서 README 5번대로 실행해 보기, `.env` 가 저장소에 없는지 확인
5. (시간이 되면) MCP 도구로 "저장된 패치 목록 보기" 추가
