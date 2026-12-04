"""✏️ 내 데이터 봇 설정 — 미니 프로젝트에서는 **이 파일 하나만** 고칩니다

   이 봇(bot_graph.py · slack_agent_bot.py)은 «무엇을 찾아 답하는 봇인가» 를 전부 여기서 읽습니다.
   기본값은 학칙 봇(10주차 학칙.pdf 전체)입니다. 내 데이터 봇으로 바꾸는 순서:

     ① 내 문서를  my_data/  폴더에 넣는다             (PDF · MD · TXT · CSV — 10주차 2교시 «형식»)
     ② python build_my_index.py                      → index_my/ 가 생긴다 (임베딩 · 저장)
     ③ 아래 «✏️» 표시 값을 내 주제로 바꾼다            (INDEX · TOPIC · 예시 질문 · 문서 이름 …)
     ④ python bot_graph.py                           → 터미널에서 먼저 확인
     ⑤ python slack_agent_bot.py                     → 슬랙에서

   ★ 10 · 12주차에 이미 만든 인덱스가 있으면 ① ② 를 건너뛰고 INDEX 에 그 폴더 경로만 적어도 됩니다.
     단, 그 인덱스를 만든 임베딩 모델과 .env 의 EMBED_MODEL 이 같아야 합니다 (다르면 차원이 달라 검색이 깨집니다).

  ⚠️ 아래 글자 안에 중괄호 { } 를 쓰지 마세요 — 프롬프트 틀(ChatPromptTemplate)이 변수로 읽습니다.
"""

import os
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ── ✏️ ① 인덱스 — 어느 폴더의 벡터 인덱스를 읽나 (이 폴더 기준 경로) ─────────────
#    학칙 봇: "index_pdf"  (10주차 slack_bot_mode 에서 복사해 온 것)
#    내 데이터: "index_my"  (build_my_index.py 가 만든 것)  ·  12주차 인덱스: "../../../12week_new/code/…"
INDEX = os.getenv("BOT_INDEX", "index_my")
INDEX_DIR = (HERE / INDEX).resolve()

# ── ✏️ ② 무엇을 하는 봇인가 ──────────────────────────────────────────────
USE_RAG = True   # 문서에서 찾아 답하는 갈래 (② Agentic RAG)  — MCP 만 하는 팀은 False
USE_MCP = True   # 메모 도구 갈래 (③ MCP 도구 + 승인)          — RAG 만 하는 팀은 False (또는 --no-mcp)

BOT_INTRO = "게임 패치노트 안내 봇"                 # 도움말 · 사용법 첫 줄
TOPIC = "패치노트"                                    # 분류 갈래 이름 (짧게 — «도구» «도움말» «일반» 과 겹치면 안 됨)
TOPIC_DESC = "리그 오브 레전드·발로란트·메이플스토리 패치노트(캐릭터·아이템·맵·시스템 변경 내용)를 찾아봐야 답할 수 있는 질문"
TOPIC_EXAMPLES = [                                # 분류 예시 2~3개 — my_data 에 실제로 있는 항목으로 (없는 항목을 쓰면 답에 끌려 나온다)
    "롤 케이틀린 어떻게 바뀌었어?",
    "발로란트 무기 너프된 거 있어?",
    "메이플 직업 상향된 거 뭐야?",
]
DOC_NAME = "게임 패치노트"                            # 프롬프트 속 «어디에서 찾나» · «…에서 찾지 못했습니다»
REWRITE_HINT = "패치노트 용어(버프·너프·상향·하향·챔피언·요원·직업·아이템·패치 버전 등)"   # 재작성할 때 쓰게 할 낱말
REWRITE_EXAMPLE = "'케틀 세졌어?' → '케이틀린 챔피언이 상향되었나요?'"
# 답 끝에 밝힐 출처의 예 — 패치 번호까지 넣어야 모델도 패치를 구분해 쓴다.
# (여기에 «찾지 못했습니다 를 붙이지 마라» 같은 지시를 덧붙여 봤으나 오히려 그 문장이 더 자주 붙어서 뺐다 — README 6번)
CITE_EXAMPLE = "롤 · 26.21 패치 · 챔피언 · 케이틀린"
TOPIC_HELP = "롤·발로란트·메이플스토리의 패치 변경 내용을 물으면 저장된 패치노트에서 찾아 출처와 함께 답합니다"

# 터미널 데모 질문 — (스레드, 질문). 같은 스레드에서 이어 묻는 줄을 꼭 넣으세요 (① 기억 확인)
DEMO = [                                          # my_data 에 실제로 있는 항목 (두 패치에 걸친 항목으로 이어 묻기 확인)
    ("thread-A", "롤 아지르 어떻게 바뀌었어?"),
    ("thread-A", "그럼 그거 어느 패치에서 바뀐 거야?"),
    ("thread-B", "발로란트 워든 너프됐어?"),
    ("thread-B", "그럼 13.11 에서는 어떻게 됐어?"),
    ("thread-E", "메이플 팬텀 뭐 바뀌었어?"),
    ("thread-C", "안녕하세요!"),
    ("thread-D", "메모 남겨줘: 메이플 패치노트 확인하기"),
    ("thread-D", "내 메모 보여줘"),
]


# ── 출처 한 줄 — 슬랙 답 아래 «📚 근거» 에 쓰인다 (10주차 metadata 의 회수) ───────────
def source_label(doc) -> str:
    """metadata 로 «어디서 왔나» 한 줄을 만든다.

    학칙 인덱스(10주차 build_index.py): article «제29조(제적)» · page
    내 데이터 인덱스(build_my_index.py): title(문서 제목 · CSV 첫 칸) · page(PDF 쪽) · row(CSV 행)
    """
    m = doc.metadata
    head = m.get("article") or m.get("title") or m.get("chapter") or ""
    where = m.get("source", "?")
    if "page" in m:
        where += f" p.{m['page']}"
    if "row" in m:
        where += f" 행{m['row']}"
    return f"{head} · {where}" if head else where


# ─────────────────────────────────────────────────────────────────────────
# ✏️ 예시 — 내 데이터 봇으로 바꾼 모습 (주석을 풀고 위 값 대신 쓰세요)
#
# INDEX = os.getenv("BOT_INDEX", "index_my")
# INDEX_DIR = (HERE / INDEX).resolve()
# BOT_INTRO = "동아리 안내 봇"
# TOPIC = "동아리"
# TOPIC_DESC = "우리 동아리의 회칙 · 모임 일정 · 회비 · 장비 대여 규칙을 찾아봐야 답할 수 있는 질문"
# TOPIC_EXAMPLES = ["회비 얼마야?", "카메라 빌리려면 어떻게 해?", "정기 모임 언제야?"]
# DOC_NAME = "동아리 자료"
# REWRITE_HINT = "회칙 용어(회비·정기모임·장비대여·가입·탈퇴 등)"
# REWRITE_EXAMPLE = "'돈 언제 내?' → '회비 납부 기한은 언제인가요?'"
# CITE_EXAMPLE = "회칙.md"
# TOPIC_HELP = "회칙 · 일정 · 회비 · 장비 대여를 물으면 동아리 자료에서 찾아 출처와 함께 답합니다"
# DEMO = [("thread-A", "회비는 얼마예요?"), ("thread-A", "그럼 그거 언제까지 내요?"), ("thread-B", "안녕!")]
