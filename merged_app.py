"""거북이의 산책 · 일차함수의 그래프와 성질 (통합 앱)

실행: streamlit run merged_app.py   (이 파일이 있는 폴더에서)
① 탐구 탭의 애니메이션은 같은 폴더의 index.html / style.css / app.js 를 합쳐서 보여 준다.
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path

import altair as alt
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="거북이의 산책 · 일차함수의 그래프와 성질", page_icon="🐢", layout="wide")

HERE = Path(__file__).parent
GREEN, ORANGE = "#26735b", "#d17a43"
KST = timezone(timedelta(hours=9))

# 화면에 보이지 않는 동안에도 응답이 지워지지 않도록 위젯 값을 붙잡아 둔다
for _k in ("s1_summary", "b_q1", "b_q2", "b_q3", "a_q1", "a_q2", "a_words", "g_why", "sid", "sname", "c_essay"):
    if _k in st.session_state:
        st.session_state[_k] = st.session_state[_k]


# ---------- 구글 시트로 응답 보내기 ----------
def sheet_url():
    """Streamlit Secrets 의 gsheet_url (Google Apps Script 웹 앱 주소). 없으면 None"""
    try:
        return st.secrets.get("gsheet_url")
    except Exception:
        return None


def submit(field, value, key):
    """'제출하기' 버튼. 구글 시트 '응답' 탭에서 학번이 같은 줄의 field 칸에 value를 적는다.
    (학번당 한 줄: 학번 | 이름 | ① 관찰 요약 | ② 일반화하기 | ③ 서술형 | 마지막 제출 시각)"""
    sid = st.session_state.get("sid", "").strip()
    name = st.session_state.get("sname", "").strip()
    if not st.button("📤 제출하기", key=key):
        return
    if not (sid and name):
        st.warning("왼쪽 사이드바에 학번과 이름을 먼저 적어 주세요.")
        return
    url = sheet_url()
    if not url:
        st.info("아직 선생님이 제출 기능을 연결하지 않았어요. (gsheet_url 설정 필요)")
        return
    now = datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S")
    try:
        r = requests.post(url, json={"sid": sid, "name": name, "field": field, "value": value, "time": now}, timeout=15)
        ok = r.ok and r.text.strip() == "ok"
    except requests.RequestException:
        ok = False
    if ok:
        st.success("제출했어요! 👍")
    else:
        st.error("제출하지 못했어요. 잠시 후 다시 눌러 보세요.")


# ---------- 도우미 ----------
def num(v):
    return f"{float(v):g}".replace("-", "−")


def eq_latex(a, b=0):
    if a == 0:
        return f"y = {float(b):g}"
    ax ="x" if a == 1 else "-x" if a == -1 else f"{float(a):g}x"
    tail = "" if b == 0 else f" + {float(b):g}" if b > 0 else f" - {abs(float(b)):g}"
    return f"y = {ax}{tail}"


def eq_text(a, b=0):
    return eq_latex(a, b).replace("-", "−")


def animation_html():
    """index.html 에 CSS와 JS를 끼워 넣어 하나의 문서로 만든다.
    제목 영역과 아래쪽 설명 카드(.insights)는 결론을 미리 알려 주므로 숨긴다."""
    html = (HERE / "index.html").read_text(encoding="utf-8")
    css = (HERE / "style.css").read_text(encoding="utf-8-sig")
    js = (HERE / "app.js").read_text(encoding="utf-8")
    embed_css = (
        "header,.intro,footer,.insights{display:none}main{padding:6px 4px 12px;max-width:none}body{background:transparent}"
        # 거북이가 많아져도 애니메이션 높이가 늘지 않도록 수직선 목록은 안에서 스크롤
        "#tracks{max-height:465px;overflow-y:auto;padding-right:4px;position:relative}"
        # 화면이 좁아도 수직선과 그래프를 좌우로 나란히 두어 세로 길이를 줄인다
        "@media(max-width:900px){.visuals{grid-template-columns:1fr 1fr}#tracks{max-height:380px}#graph{height:340px}"
        ".walk-card,.graph-card{padding:16px 12px}}"
    )
    html = html.replace('<link rel="stylesheet" href="style.css">', f"<style>{css}\n{embed_css}</style>")
    return html.replace('<script src="app.js"></script>', f"<script>{js}</script>")


def plane(lines, gaps=None, R=10, height=420, numbered=True):
    """좌표평면에 직선들을 그린다. lines: [(a, b, color, label)], gaps: [(x, y0, y1)]"""
    dom = alt.Scale(domain=[-R, R])
    x = alt.X("x:Q", scale=dom, title="x", axis=alt.Axis(tickCount=min(2 * R, 20)))
    y = alt.Y("y:Q", scale=dom, title="y", axis=alt.Axis(tickCount=min(2 * R, 20)))
    layers = [
        alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#555").encode(x="x:Q"),
        alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color="#555").encode(y="y:Q"),
    ]
    if gaps:
        seg = pd.DataFrame([{"x": gx, "y": y0, "y2": y1} for gx, y0, y1 in gaps])
        layers.append(
            alt.Chart(seg).mark_rule(clip=True, color="#888", strokeDash=[3, 3], strokeWidth=1.5).encode(x=x, y=y, y2="y2:Q")
        )
    rows = []
    for i, (a, b, c, label) in enumerate(lines):
        key = f"{'①②③④'[i]} {label}" if numbered else label
        rows += [{"x": -R, "y": -a * R + b, "식": key}, {"x": R, "y": a * R + b, "식": key}]
    keys = list(dict.fromkeys(r["식"] for r in rows))
    color = alt.Color(
        "식:N",
        scale=alt.Scale(domain=keys, range=[l[2] for l in lines]),
        legend=alt.Legend(title=None, orient="top", labelFontSize=14),
    )
    dash = alt.StrokeDash("식:N", scale=alt.Scale(domain=keys, range=[[1, 0], [8, 4], [2, 3], [10, 2]][: len(keys)]), legend=None)
    layers.append(alt.Chart(pd.DataFrame(rows)).mark_line(clip=True, strokeWidth=3).encode(x=x, y=y, color=color, strokeDash=dash))
    return alt.layer(*layers).properties(height=height)


# ---------- 사이드바 ----------
with st.sidebar:
    st.header("🐢 거북이의 산책")
    st.text_input("학번", key="sid", placeholder="예: 20207")
    st.text_input("이름", key="sname", placeholder="예: 김수학")
    st.markdown("**오늘의 개념** 기울기와 그래프의 **가파름**, 두 일차함수의 그래프의 **평행**과 **평행이동**")
    st.markdown(
        "**학습 목표**\n\n"
        "일차함수의 그래프의 가파름, 평행과 평행이동을 거북이의 속도와 출발 위치에 연결 지어 이해하고 설명할 수 있다."
    )
    st.divider()
    st.markdown(
        "**활동 순서**\n\n"
        "**① 탐구**\n"
        "1. 자유 탐구\n"
        "2. 기울기와 가파름\n"
        "3. 평행과 평행이동\n\n"
        "**② 일반화하기** — 일차함수의 언어로 정리하기\n\n"
        "**③ 확인 학습** — 문제로 점검하기"
    )
    st.divider()
    st.caption("x: 시간(초) · y: 위치(m)\n\n속도 → 기울기, 출발 위치 → y절편")

st.title("🐢 거북이의 산책 — 일차함수의 그래프와 성질")
tab1, tab2, tab3 = st.tabs(["① 탐구", "② 일반화하기", "③ 확인 학습"])

# ===== ① 탐구 =====
STEPS = ["1. 자유 탐구", "2. 기울기와 가파름", "3. 평행과 평행이동"]
LOCKS = ["", "관찰한 결과를 적으면 **2단계**가 열려요.", "질문 3까지 맞히면 **3단계**가 열려요."]

with tab1:
    # 열린 단계까지만 고를 수 있다 (한 번 열린 단계는 계속 열려 있음)
    opened = st.session_state.setdefault("opened", 1)
    cur = st.session_state.get("cur_step", STEPS[0])
    step = st.segmented_control(
        "활동 단계",
        STEPS[:opened],
        default=cur if cur in STEPS[:opened] else STEPS[0],
        key=f"step_{opened}",  # 단계가 열릴 때마다 새 선택지로 다시 만든다
    ) or cur
    st.session_state["cur_step"] = step
    n = STEPS.index(step) + 1

    guide = st.container(border=True)  # 활동 안내 (애니메이션 위)
    st.iframe(animation_html(), height="content")  # 단계를 바꿔도 다시 그려지지 않는다
    below = st.container(border=True)  # 질문·정리 (애니메이션 바로 아래)

    with guide:
        # 애니메이션이 이 표시를 읽고 단계에 맞는 '탐구 상황' 버튼만 보여 준다
        st.html(f'<span data-turtle-step="{n}" hidden></span>')
        if n == 1:
            st.markdown("#### 1. 자유 탐구")
            st.markdown(
                "자유롭게 거북이들의 **속도**와 **출발 위치**를 조정하여 거북이의 움직임이 "
                "**일차함수의 그래프**로 어떻게 표현되는지 관찰해 봅시다."
            )
            st.caption("속도·출발 위치 정하기 → ＋ 거북이 추가 → ▶ 함께 산책 시작")
        elif n == 2:
            st.markdown("#### 2. 속도가 다르면 그래프는 어떻게 다를까?")
            st.markdown(
                "**[같은 출발, 다른 속도]** 버튼을 누르고 **▶ 함께 산책 시작**을 눌러 보세요. "
                "네 거북이 $y = x$, $y = 3x$, $y = -x$, $y = -3x$ 가 같은 곳에서 출발합니다."
            )
            st.caption("💡 예상이 맞는지 궁금하면 속도를 바꿔 거북이를 하나 더 추가해 확인해 보세요.")
        else:
            st.markdown("#### 3. 속도가 같으면 그래프는 어떻게 될까?")
            st.markdown(
                "**[같은 속도, 다른 출발]** 버튼을 누르고 **▶ 함께 산책 시작**을 눌러 보세요. "
                "세 거북이 $y = 2x$, $y = 2x + 4$, $y = 2x - 4$ 가 같은 속도로 걷습니다."
            )
            st.caption("💡 예상이 맞는지 궁금하면 출발 위치를 바꿔 거북이를 하나 더 추가해 확인해 보세요.")

        st.caption("⬇ 정리 칸과 질문은 애니메이션 바로 아래에 있어요.")

    with below:
        if n == 1:
            st.markdown("##### ✏️ 관찰한 결과를 요약하고 발표해 봅시다")
            summary = st.text_area(
                "거북이의 **속도**와 **출발 위치**에 따라 그래프가 어떻게 달라졌나요? 발견한 것을 적어 보세요.",
                key="s1_summary",
                height=110,
                placeholder="예: 속도가 … 인 거북이의 그래프는 …",
            )
            if summary.strip():
                if opened < 2:
                    st.session_state["opened"] = opened = 2
                    st.rerun()
                with st.expander("💬 친구들은 이런 것을 발견했어요"):
                    st.markdown(
                        "- 더 앞에서 출발한 거북이의 y절편이 더 위에 있다.\n"
                        "- 더 빠른 거북이의 그래프의 기울기가 더 크다.\n"
                        "- 더 느린 거북이의 기울기가 더 느리다."
                    )
                submit("① 관찰 요약", summary.strip(), key="send_s1")

        elif n == 2:
            b1 = st.radio(
                "질문 1. 속도가 양수인 두 거북이 중 그래프가 더 가파른 것은?",
                ["$y = x$", "$y = 3x$", "똑같다"],
                index=None,
                horizontal=True,
                key="b_q1",
            )
            if b1 == "$y = 3x$":
                st.success("맞아요. 더 빠른 거북이($3$ m/s)의 그래프가 더 가파르게 올라가요.")
            elif b1:
                st.error("두 거북이가 1초 동안 움직인 거리를 비교해 보세요. 그래프는 어느 쪽이 더 빨리 올라가나요?")

            b2 = st.radio(
                "질문 2. 속도가 음수인 두 거북이 중 그래프가 더 가파른 것은?",
                ["$y = -x$", "$y = -3x$", "똑같다"],
                index=None,
                horizontal=True,
                key="b_q2",
            )
            if b2 == "$y = -3x$":
                st.success("맞아요. 왼쪽으로 더 빠르게 걷는 거북이($-3$ m/s)의 그래프가 더 가파르게 내려가요.")
            elif b2 == "$y = -x$":
                st.error("기울기는 $-1$이 $-3$보다 크지만, 1초 동안 더 멀리 가는 거북이는 누구인가요? 그래프를 다시 비교해 보세요.")
            elif b2:
                st.error("두 거북이가 1초 동안 움직인 거리를 비교해 보세요.")

            if b1 == "$y = 3x$" and b2 == "$y = -3x$":
                b3 = st.radio(
                    "질문 3. 기울기가 양수일 때는 클수록, 음수일 때는 작을수록 더 가파랐어요. "
                    "그렇다면 그래프가 얼마나 가파른지는 기울기의 무엇으로 정해질까요?",
                    ["기울기의 크기 (큰 수일수록 가파르다)", "기울기의 절댓값 (부호를 뗀 값이 클수록 가파르다)", "y절편"],
                    index=None,
                    key="b_q3",
                )
                if b3 and b3.startswith("기울기의 절댓값"):
                    if opened < 3:
                        st.session_state["opened"] = opened = 3
                        st.rerun()
                    st.success(
                        "맞아요! **기울기의 절댓값이 클수록 그래프가 더 가파릅니다.** "
                        "거북이로 보면 빠르기(속도의 크기)가 클수록 가파른 것이에요."
                    )
                    st.info(
                        "📌 **가파르다**는 표현을 이렇게 말할 수도 있어요.\n\n"
                        "- 그래프가 **y축에 더 가깝다**\n"
                        "- **x가 같은 만큼 증가할 때 y가 더 많이 증가(또는 감소)한다**"
                    )
                elif b3 == "y절편":
                    st.error("네 거북이는 출발 위치(y절편)가 모두 $0$으로 같아요. 그런데도 가파른 정도가 달랐지요?")
                elif b3:
                    st.error("$-3$은 $-1$보다 작은데 더 가팔랐어요. 부호를 떼고 비교하면 어떤가요?")

        else:
            a1 = st.radio(
                "질문 1. 같은 시간에 거북이 1($y = 2x$)과 거북이 2($y = 2x + 4$) 사이의 거리는 어떻게 되나요?",
                ["시간이 지나도 항상 같다", "점점 커진다", "점점 작아진다"],
                index=None,
                horizontal=True,
                key="a_q1",
            )
            if a1 == "시간이 지나도 항상 같다":
                st.success("맞아요. 두 거북이는 속도가 같아서 처음 벌어진 $4$ m가 그대로 유지돼요. 그래프의 ‘+4’ 표시를 확인해 보세요.")
            elif a1:
                st.error("시간 슬라이더를 움직이며 수직선 위 두 거북이의 간격과 그래프의 ‘+4’ 표시를 살펴보세요.")

            a2 = st.radio(
                "질문 2. 그렇다면 두 거북이의 그래프는 어떤 관계인가요?",
                ["한 점에서 만난다", "만나지 않는다 (평행하다)"],
                index=None,
                horizontal=True,
                key="a_q2",
            )
            if a2 == "만나지 않는다 (평행하다)":
                st.success("맞아요. 거리가 $0$이 되는 순간이 없으니 두 그래프는 만나지 않아요. **속도(기울기)가 같은 두 그래프는 서로 평행**해요.")
            elif a2:
                st.error("만나려면 두 거북이 사이의 거리가 $0$이 되는 순간이 있어야 해요. 그런 순간이 있나요?")

            if a2 == "만나지 않는다 (평행하다)":
                words = st.text_input(
                    "질문 3. $y = 2x$ 의 그래프와 $y = 2x + 4$ 의 그래프 사이의 관계를 무엇이라고 부르면 좋을까요? "
                    "모둠에서 이야기해 보고 적어 보세요.",
                    key="a_words",
                    placeholder="예: 그래프를 … 했다",
                )
                if words.strip():
                    st.success(
                        f"「{words.strip()}」 — 이런 표현도 좋네요!\n\n"
                        "그래프가 기울어진 정도는 그대로인 채, 한 방향으로 일정한 거리만큼 움직였어요. "
                        "수학자들은 이러한 이동을 **평행이동**이라고 부르기로 약속했어요.\n\n"
                        "$y = 2x + 4$ 의 그래프는 $y = 2x$ 의 그래프를 y축 방향으로 $4$만큼, "
                        "$y = 2x - 4$ 의 그래프는 y축 방향으로 $-4$만큼 평행이동한 것이에요."
                    )

        if n < len(STEPS):
            if opened > n:
                st.info(f"✅ 다음 단계가 열렸어요. 위에서 **{STEPS[n]}** 을(를) 눌러 넘어가세요.")
            else:
                st.caption(f"🔒 {LOCKS[n]}")

# ===== ② 일반화하기 =====
CASES = {
    "C": "기울기도 y절편도 같은 두 일차함수",
    "A": "기울기가 같고 y절편이 다른 두 일차함수",
    "B": "기울기가 다른 두 일차함수",
}
ORDER = list(CASES)

with tab2:
    st.subheader("거북이에서 일차함수로 — 발견한 내용을 일반화해 봅시다")
    st.markdown(
        "이제 거북이 대신 두 일차함수 $y = ax + b$ 와 $y = cx + d$ 로 생각해 봅시다. "
        "**속도는 기울기**, **출발 위치는 y절편**이 됩니다. 이번에는 $x < 0$ 인 부분까지 그래프가 그려집니다."
    )
    with st.expander("거북이의 말 ↔ 일차함수의 말"):
        st.markdown(
            "| 거북이 | 일차함수 |\n|---|---|\n"
            "| 시간 | $x$ |\n| 위치 | $y$ |\n"
            "| 속도 | 기울기 $a$, $c$ |\n| 출발 위치 | y절편 $b$, $d$ |\n"
            "| 같은 시간에 두 거북이 사이의 거리 | 같은 $x$에서 두 함수값의 차 |"
        )
    st.markdown(
        "처음에는 두 그래프가 완전히 겹쳐 있습니다. 아래 순서대로 세 상황을 만들어 보세요.\n\n"
        "- **상황 1.** 기울기도 y절편도 같은 두 일차함수 — 처음 그대로 관찰합니다.\n"
        "- **상황 2.** 기울기가 같고 y절편이 다른 두 일차함수 — $d$ 만 천천히 움직여 봅니다.\n"
        "- **상황 3.** 기울기가 다른 두 일차함수 — 이번에는 $c$ 를 바꿔 봅니다.\n\n"
        "상황마다 그래프를 관찰하고 **질문**에 답한 뒤, 세 상황을 모두 살펴보았으면 맨 아래에 정리해 봅시다."
    )

    ctrl, graph = st.columns([1, 2.6], gap="large")
    with ctrl:
        st.markdown("**① $y = ax + b$** (초록 실선)")
        a = st.slider("기울기 a", -5.0, 5.0, 2.0, 0.5, key="g_a")
        b = st.slider("y절편 b", -6, 6, 0, 1, key="g_b")
        st.markdown("**② $y = cx + d$** (주황 점선)")
        c = st.slider("기울기 c", -5.0, 5.0, 2.0, 0.5, key="g_c")
        d = st.slider("y절편 d", -6, 6, 0, 1, key="g_d")

    valid = a != 0 and c != 0
    same_slope, same_int = a == c, b == d
    case = None if not valid else "B" if not same_slope else "C" if same_int else "A"

    with ctrl:
        st.latex(eq_latex(a, b))
        st.latex(eq_latex(c, d))
        if valid:
            st.info(f"지금은 **상황 {ORDER.index(case) + 1}**\n\n{CASES[case]}")
        else:
            st.warning(
                "기울기가 0이면 그래프가 x축에 평행한 직선이 되어 일차함수가 아니에요(상수함수). "
                "기울기를 0이 아닌 값으로 바꾸면 아래 질문이 다시 나타나요."
            )
    with graph:
        # 기울기가 0이어도 좌표평면과 그래프는 항상 그린다
        gaps = [(v, a * v + b, c * v + d) for v in range(-10, 11)]
        st.altair_chart(
            plane([(a, b, GREEN, eq_text(a, b)), (c, d, ORANGE, eq_text(c, d))], gaps, height=600),
            width="stretch",
        )
        st.caption("회색 점선: 같은 x에서 두 함수값의 차")

    # 상황이 바뀌면 이전 상황의 응답을 지운다
    if st.session_state.get("g_case") != case:
        st.session_state["g_case"] = case
        for k in ("g_q1", "g_q2", "g_q4"):
            st.session_state[k] = None
    done = st.session_state.setdefault("g_done", set())

    if valid:
        st.divider()
        ok1 = ok2 = False
        g1 = st.radio(
            "질문 1. 같은 x에서 두 함수값의 차(회색 점선의 길이)는 x에 따라 어떻게 되나요?",
            ["x의 값과 상관없이 항상 같다", "x의 값에 따라 변한다"],
            index=None,
            horizontal=True,
            key="g_q1",
        )
        if g1:
            ok1 = (g1.startswith("x의 값과 상관없이")) == same_slope
            if not ok1:
                st.error("회색 점선들의 길이를 왼쪽 끝부터 오른쪽 끝까지 비교해 보세요. 길이가 모두 같은가요?")
            elif case == "A":
                st.success(f"맞아요. 기울기가 같아서 두 함수값의 차는 어디서나 $|d - b| = {float(abs(d - b)):g}$ 로 일정해요.")
            elif case == "C":
                st.success("맞아요. 두 함수의 식이 같아서 함수값의 차는 항상 $0$이에요.")
            else:
                st.success("맞아요. 기울기가 달라서 함수값의 차가 x에 따라 줄어들거나 늘어나요.")

        g2 = st.radio(
            "질문 2. 그렇다면 두 그래프(직선)는 어떤 관계인가요?",
            ["한 점에서 만난다", "만나지 않는다 (평행하다)", "완전히 겹친다 (일치한다)"],
            index=None,
            horizontal=True,
            key="g_q2",
        )
        # 기울기가 다를 때 교점이 좌표평면(−10 ~ 10) 밖에 있는지
        xm = (d - b) / (a - c) if case == "B" else 0
        offscreen = case == "B" and not (abs(xm) <= 10 and abs(a * xm + b) <= 10)
        if g2:
            truth = {"A": "만나지", "B": "한 점", "C": "겹친다"}[case]
            ok2 = truth in g2
            if ok2 and case == "A":
                st.success("맞아요. 함수값의 차가 $0$이 되는 곳이 없으니 두 그래프는 만나지 않아요. **기울기가 같고 y절편이 다른 두 일차함수의 그래프는 서로 평행**해요.")
            elif ok2 and case == "C":
                st.success("맞아요. 기울기와 y절편이 모두 같으면 두 그래프는 **일치**해요.")
            elif ok2 and offscreen:
                st.success(
                    "맞아요. 지금 화면 안에서는 만나지 않지만, 두 직선은 기울기가 달라 **평행하지 않으므로** "
                    "더 연장하면 한 점에서 만나요."
                )
            elif ok2:
                st.success(f"맞아요. 두 그래프는 $x = {float(round(xm, 2)):g}$ 에서 만나요. **기울기가 다른 두 일차함수의 그래프는 한 점에서 만나요.**")
            elif offscreen and "만나지" in g2:
                st.error(
                    "화면 안에서는 만나지 않는 것처럼 보이지요. 그런데 두 기울기가 같나요? "
                    "기울기가 다르면 평행하지 않으므로, 더 연장하면 한 점에서 만나요."
                )
            elif case == "A":
                st.error("만나려면 두 함수값의 차가 $0$이 되는 곳이 있어야 해요. 그래프에서 그런 곳을 찾을 수 있나요?")
            elif case == "C":
                st.error("두 식을 비교해 보세요. 서로 다른 점이 있나요?")
            else:
                st.error("그래프의 왼쪽 끝부터 오른쪽 끝까지 살펴보세요. 회색 점선의 길이가 $0$이 되는 곳이 있나요?")

        # 상황 2: 평행이동의 방향과 거리
        if case == "A":
            shift = st.number_input(
                "질문 3. ② 의 그래프는 ① 의 그래프를 y축 방향으로 얼마만큼 평행이동한 것인가요?",
                value=None,
                step=1.0,
                format="%g",
                placeholder="숫자를 입력하세요",
                key="g_q3",
            )
            if shift is not None:
                if shift == d - b:
                    st.success(
                        f"맞아요. $y = cx + d$ 의 그래프는 $y = ax + b$ 의 그래프를 y축 방향으로 $d - b = {float(d - b):g}$ 만큼 평행이동한 것이에요. "
                        "기울기가 같으니 기울어진 정도는 그대로이고, y절편의 차만큼 옮겨졌어요."
                    )
                elif shift == b - d:
                    st.error("거리는 맞아요. ① 에서 ② 로 옮길 때 위쪽인가요, 아래쪽인가요? 방향을 다시 확인해 보세요.")
                elif shift == d:
                    st.error(f"${float(d):g}$ 는 ② 의 y절편이에요. ① 의 y절편 $b$ 에서 얼마나 옮겨졌는지 생각해 보세요.")
                else:
                    st.error("$x = 0$ 일 때 두 그래프가 지나는 점(y절편)을 비교해 보세요.")

        # 상황 3: 가파름 비교
        if case == "B":
            steep = st.radio(
                "질문 4. 두 그래프 중 더 가파른 것은?",
                ["① 이 더 가파르다", "② 가 더 가파르다", "똑같이 가파르다"],
                index=None,
                horizontal=True,
                key="g_q4",
            )
            if steep:
                truth = "①" if abs(a) > abs(c) else "②" if abs(c) > abs(a) else "똑같이"
                if steep.startswith(truth):
                    st.success(
                        f"맞아요. $|a| = {float(abs(a)):g}$, $|c| = {float(abs(c)):g}$ 이니까요. "
                        "**기울기의 절댓값이 클수록 그래프가 더 가파릅니다.**"
                    )
                else:
                    st.error("기울기의 부호를 떼고(절댓값으로) 비교해 보세요.")

        if ok1 and ok2:
            done.add(case)

    st.divider()
    st.markdown("**살펴본 상황**")
    cols = st.columns(3)
    for i, (key, name) in enumerate(CASES.items()):
        cols[i].markdown(f"{'✅' if key in done else '⬜'} **상황 {i + 1}.** {name}")

    why = st.text_area(
        "✏️ 살펴본 내용을 정리해 봅시다. "
        "(1) 기울기가 같고 y절편이 다른 두 일차함수의 그래프는 어떤 관계인가요? **평행이동**이라는 말을 넣어 설명해 보세요. "
        "(2) 일차함수의 그래프가 더 가파른지는 기울기의 무엇으로 알 수 있나요?",
        key="g_why",
        height=130,
        placeholder="예: (1) a = c 이고 b ≠ d 이면 …  (2) …",
    )
    if why.strip():
        with st.expander("예시 답안과 비교하기"):
            st.markdown(
                "- (1) $a = c$ 이고 $b \\ne d$ 이면, 같은 $x$에서 두 함수값의 차가 항상 일정하여 두 그래프는 만나지 않는다. "
                "두 그래프는 **평행**하다. 이때 $y = cx + d$ 의 그래프는 $y = ax + b$ 의 그래프를 "
                "y축 방향으로 $d - b$ 만큼 **평행이동**한 것이다.\n"
                "- (2) 기울기의 **절댓값**이 클수록 그래프가 더 가파르다(y축에 더 가깝다)."
            )
        seen = ", ".join(f"상황 {ORDER.index(k) + 1}" for k in ORDER if k in done) or "없음"
        submit(
            "② 일반화하기",
            f"{why.strip()}\n(살펴본 상황: {seen})",
            key="send_g",
        )

    with st.expander("📌 정리"):
        st.markdown(
            "**기울기와 가파름** 일차함수 $y = ax + b$ 의 그래프는 기울기의 절댓값 $|a|$ 가 클수록 더 가파르다. "
            "(그래프가 y축에 더 가깝다.)\n\n"
            "**평행** 기울기가 같고 y절편이 다른 두 일차함수의 그래프는 서로 **평행**하다.\n\n"
            "**평행이동** 한 도형을 일정한 방향으로 일정한 거리만큼 옮기는 것을 **평행이동**이라고 한다. "
            "일차함수 $y = ax + b$ 의 그래프는 $y = ax$ 의 그래프를 y축 방향으로 $b$만큼 평행이동한 직선이다."
        )

# ===== ③ 확인 학습 (평행 전용 앱과 같음) =====
with tab3:
    st.subheader("배운 내용을 확인해 봅시다")

    # --- 문제 1: 평행한 그래프 고르기 ---
    st.markdown("**문제 1.** 다음 중 $y = -3x + 1$ 의 그래프와 **평행한** 것은?")
    o1 = ["$y = 3x + 1$", "$y = -3x - 4$", r"$y = -\dfrac{1}{3}x + 1$", "$y = x - 3$"]
    q1 = st.radio("문제 1", o1, index=None, horizontal=True, key="c_q1", label_visibility="collapsed")
    if q1:
        if q1 == o1[1]:
            st.success("정답! 기울기가 $-3$으로 같고 y절편이 달라요. 속도가 같은 두 거북이는 거리가 변하지 않아요.")
        elif q1 == o1[0]:
            st.error("출발 위치(y절편 $1$)는 같지만 속도가 $3$과 $-3$으로 달라요. 두 거북이는 서로 반대 방향으로 걸어요.")
        else:
            st.error("평행하려면 두 거북이의 무엇이 같아야 했나요? ② 일반화하기 탭에서 다시 확인해 보세요.")

    st.divider()

    # --- 문제 2: 그래프와 식 짝짓기 (기울기의 절댓값과 가파름) ---
    st.markdown(
        "**문제 2.** 아래 좌표평면에 세 일차함수의 그래프 ㉠, ㉡, ㉢ 이 그려져 있습니다. "
        "각 식에 알맞은 그래프를 골라 짝지어 보세요."
    )
    MATCH = [  # (식 LaTeX, 기울기, 정답 그래프)
        (r"y = -3x", -3, "㉢"),
        (r"y = x", 1, "㉡"),
        (r"y = -\dfrac{1}{3}x", -1 / 3, "㉠"),
    ]
    pic, ans_col = st.columns([1.4, 1], gap="large")
    with pic:
        st.altair_chart(
            plane(
                [(-1 / 3, 0, "#527fc1", "㉠"), (1, 0, GREEN, "㉡"), (-3, 0, ORANGE, "㉢")],
                R=6,
                height=380,
                numbered=False,
            ),
            width="stretch",
        )
    with ans_col:
        with st.form("c_q2_form"):
            picks = [
                st.selectbox(f"${tex}$", ["㉠", "㉡", "㉢"], index=None, placeholder="그래프 고르기", key=f"c_q2_{i}")
                for i, (tex, _, _) in enumerate(MATCH)
            ]
            checked = st.form_submit_button("확인")
        if checked:
            st.session_state["c_q2_checked"] = True
        if st.session_state.get("c_q2_checked") and all(picks):
            right = [p == m[2] for p, m in zip(picks, MATCH)]
            if all(right):
                st.success(
                    "정답! 기울기의 **절댓값**이 $3 > 1 > \\dfrac{1}{3}$ 이므로 $y = -3x$ 가 가장 가파르고(y축에 가장 가깝고), "
                    "$y = -\\dfrac{1}{3}x$ 가 가장 완만해요. 기울기의 부호로 오른쪽 위로 향하는지 아래로 향하는지도 알 수 있어요."
                )
            else:
                wrong = ", ".join(f"${m[0]}$" for r, m in zip(right, MATCH) if not r)
                st.error(
                    f"다시 생각해 보세요: {wrong}\n\n"
                    "① 기울기의 **부호**로 그래프가 오른쪽 위로 향하는지, 아래로 향하는지 보세요. "
                    "② 기울기의 **절댓값**이 클수록 그래프가 더 가팔라요(y축에 더 가까워요)."
                )
        elif st.session_state.get("c_q2_checked"):
            st.warning("세 식 모두 그래프를 골라 주세요.")

    st.divider()

    # --- 문제 3: 타는 양초 (평행이동, 서술형) ---
    st.markdown(
        "**문제 3. 타는 양초** 🕯️ (서술형)\n\n"
        "길이가 $150$ mm인 양초 A는 불을 붙이면 $1$분에 $2$ mm씩 짧아져서, $x$분 뒤의 길이가 $y = -2x + 150$ (mm)입니다. "
        "양초 B는 양초 A보다 $30$ mm 더 길고, 같은 빠르기로 탑니다.\n\n"
        "양초 B의 그래프는 양초 A의 그래프를 어떻게 **평행이동**한 것인지 쓰고, 양초 B의 식을 구하세요. "
        "그렇게 생각한 **이유**도 함께 설명해 보세요."
    )
    essay = st.text_area(
        "문제 3 답안",
        key="c_essay",
        height=140,
        placeholder="예: 양초 B의 그래프는 양초 A의 그래프를 … 방향으로 … 만큼 평행이동한 것이다. 왜냐하면 …",
        label_visibility="collapsed",
    )
    if essay.strip():
        submit("③ 서술형", essay.strip(), key="send_c")
        with st.expander("예시 답안과 비교하기"):
            st.markdown(
                "양초 B의 그래프는 양초 A의 그래프를 **y축 방향으로 $30$만큼 평행이동**한 것이고, 식은 $y = -2x + 180$ 이다.\n\n"
                "**이유:** 두 양초는 타는 빠르기가 같으므로 기울기가 $-2$로 같다. 그래서 그래프가 기울어진 정도는 그대로이다. "
                "처음 길이만 $30$ mm 길어서 어느 순간에 비교해도 양초 B가 $30$ mm 더 길므로, 그래프는 위로 $30$만큼 옮겨진다."
            )
            st.altair_chart(
                plane([(-2, 150, GREEN, "양초 A: y = −2x + 150"), (-2, 180, ORANGE, "양초 B: y = −2x + 180")], R=200, height=320),
                width="stretch",
            )
