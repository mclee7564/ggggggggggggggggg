import base64
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="CASE 307 | 사라진 연구 기록",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- Assets: search beside this file first, then common extraction folders ---
HERE = Path(__file__).resolve().parent
ASSET_DIR_CANDIDATES = [
    HERE / "assets",
    Path.cwd() / "assets",
    HERE / "science_mystery_game" / "assets",
]
ASSET_DIR = next((p for p in ASSET_DIR_CANDIDATES if p.is_dir()), HERE / "assets")


def asset_path(filename):
    path = ASSET_DIR / filename
    return path if path.is_file() else None


def image_data_uri(filename):
    path = asset_path(filename)
    if not path:
        return None
    suffix = path.suffix.lower()
    mime = "image/png" if suffix == ".png" else "image/jpeg"
    encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
    return f"data:{mime};base64,{encoded}"


def show_image(filename, caption=None):
    path = asset_path(filename)
    if path:
        st.image(str(path), caption=caption, use_container_width=True)
    else:
        st.warning(f"이미지 파일을 찾을 수 없습니다: {ASSET_DIR / filename}")


SUSPECTS = {
    "김도윤": {
        "age": 24, "role": "화학 연구원", "traits": "오른손잡이",
        "items": ["검은색 볼펜", "라이터"],
        "image": "kim_doyoon.png",
        "statement": "사건 당시 연구실 근처에 잠깐 들렀다고 진술했다.",
    },
    "이서연": {
        "age": 27, "role": "물리 연구원", "traits": "왼손잡이",
        "items": ["파란색 볼펜", "온도계"],
        "image": "lee_seoyeon.png",
        "statement": "사건 당시 온도 측정 장비를 정리하고 있었다고 진술했다.",
    },
    "박민준": {
        "age": 31, "role": "시설 관리 담당자", "traits": "오른손잡이",
        "items": ["검은색 볼펜", "자석"],
        "image": "park_minjun.png",
        "statement": "사건 당시 보관함 주변 시설을 점검했다고 진술했다.",
    },
}

if "page" not in st.session_state:
    st.session_state.page = "home"
if "found" not in st.session_state:
    st.session_state.found = []
if "active_evidence" not in st.session_state:
    st.session_state.active_evidence = None
if "show_suspects" not in st.session_state:
    st.session_state.show_suspects = False
if "answer_age" not in st.session_state:
    st.session_state.answer_age = 0
if "accusation" not in st.session_state:
    st.session_state.accusation = None


# --- Compact, fixed-height layout ---
st.markdown("""
<style>
:root { color-scheme: dark; }
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    height: 100vh !important;
    overflow: hidden !important;
}
[data-testid="stHeader"], [data-testid="stToolbar"], footer,
[data-testid="stSidebar"], [data-testid="stStatusWidget"] {
    display: none !important;
}
[data-testid="stMainBlockContainer"] {
    max-width: 1180px !important;
    height: 100vh !important;
    padding: 1.1rem 1.7rem 0.7rem !important;
    overflow: hidden !important;
}
.stApp { background: #080f1c !important; color: #ffffff !important; }
[data-testid="stAppViewContainer"] { background-color: #080f1c !important; }
[data-testid="stMarkdown"], [data-testid="stMarkdown"] p,
[data-testid="stMarkdown"] li, [data-testid="stWidgetLabel"],
[data-testid="stCaptionContainer"], .stText, label,
h1, h2, h3, h4, p, span { color: #ffffff !important; }
[data-testid="stCaptionContainer"] p { color: #d7e0ee !important; }
[data-testid="stAlert"] { background: rgba(8, 16, 29, .97) !important; border: 1px solid #71839e !important; }
[data-testid="stAlert"] p, [data-testid="stAlert"] span { color: #ffffff !important; }
[data-testid="stNumberInput"] input { color: #ffffff !important; background: #172338 !important; }
[data-testid="stRadio"] label { color: #ffffff !important; }

h1 { font-size: 2rem !important; margin-bottom: .25rem !important; }
h2 { font-size: 1.35rem !important; }
p { margin-bottom: .35rem !important; }
.stButton > button {
    min-height: 2.6rem; border-radius: 9px;
    border: 1px solid #8996aa; background: #26354b; color: white;
}
.stButton > button:hover { border-color: #dce6f5; color: white; background: #354963; }
div[data-testid="stVerticalBlock"] { gap: .45rem; }
div[data-testid="stAlert"] { padding: .55rem .8rem; }
div[data-testid="stImage"] img { object-fit: contain; }
.panel {
    background: rgba(7, 14, 26, .98);
    border: 1px solid rgba(210, 222, 240, .55);
    border-radius: 14px; padding: 1rem 1.2rem;
}
.room-title {
    display: inline-block; background: rgba(8, 15, 27, .84);
    padding: .55rem 1rem; border-radius: 10px;
    border: 1px solid #71819a; margin-bottom: .6rem;
}
.muted { color: #c4cede; font-size: .9rem; }
</style>
""", unsafe_allow_html=True)


def go(page):
    st.session_state.page = page
    st.session_state.active_evidence = None
    st.rerun()


def mark_found(key):
    if key not in st.session_state.found:
        st.session_state.found.append(key)


def room_background(filename):
    uri = image_data_uri(filename)
    if uri:
        st.markdown(
            f"""<style>
            [data-testid="stAppViewContainer"] {{
                background-image: linear-gradient(rgba(5,10,20,.78), rgba(5,10,20,.84)), url("{uri}");
                background-size: cover; background-position: center;
                background-attachment: fixed;
            }}
            </style>""",
            unsafe_allow_html=True,
        )


def header(title, subtitle=""):
    st.markdown(f'<div class="room-title"><h1>{title}</h1><span class="muted">{subtitle}</span></div>',
                unsafe_allow_html=True)


def suspect_info():
    st.markdown("### 용의자 정보")
    cols = st.columns(3)
    for col, (name, data) in zip(cols, SUSPECTS.items()):
        with col:
            show_image(data["image"])
            st.markdown(f"**{name} · {data['age']}세**")
            st.caption(data["role"])
            st.write("소지품: " + ", ".join(data["items"]))
            st.caption(data["statement"])


def evidence_content(which):
    if which == "ink":
        st.markdown("### 증거 1. 번진 메모지")
        st.write("현장에서 잉크가 번진 메모지가 발견되었다. 현장 메모와 용의자들의 볼펜으로 같은 조건에서 잉크를 번지게 한 결과를 비교해 보자.")
        show_image("ink_comparison.png", "현장 메모와 세 용의자의 볼펜 비교")
        st.caption("현장 메모와 각 용의자의 볼펜으로 만든 잉크 번짐을 직접 비교해 보자.")
        if st.button("이 증거 기록하기", key="record_ink"):
            mark_found("ink")
            st.success("증거 1을 기록했어.")

    elif which == "age":
        st.markdown("### 증거 2. 숫자가 적힌 메모")
        st.write("메모에는 다음 과학 문제가 적혀 있다. 문제를 풀고 결과값을 확인하자.")
        st.markdown("**어떤 물체가 120m를 이동하는 데 5초가 걸렸다. 평균 속력은 얼마일까?**")
        st.number_input("계산한 값 입력", min_value=0, max_value=200, step=1, key="answer_age")
        if st.button("정답 확인", key="check_age"):
            if st.session_state.answer_age == 24:
                st.success("정답! 결과값은 24야.")
                mark_found("age")
            else:
                st.error("다시 계산해 보자. 이동 거리와 걸린 시간을 확인해 봐!")
        st.caption("과학 개념: 평균 속력 = 이동 거리 ÷ 걸린 시간")

    elif which == "rod":
        st.markdown("### 증거 3. 길어진 금속 막대")
        show_image("storage_room.png", "보관함 주변")
        st.write("보관함 근처에서 평소보다 길어진 금속 막대가 발견되었다.")
        st.info("금속은 열을 받으면 일반적으로 길이가 늘어나는 열팽창 현상을 보인다. 현장에 열이 가해졌을 가능성이 있다.")
        st.write("용의자들의 소지품 중 열을 낼 수 있는 물건이 있는지 확인해 보자.")
        st.caption("과학 개념: 고체의 열팽창")
        if st.button("이 증거 기록하기", key="record_rod"):
            mark_found("rod")
            st.success("증거 3을 기록했어.")


def evidence_overlay():
    which = st.session_state.active_evidence
    if not which:
        return
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    top_left, top_right = st.columns([8, 1])
    with top_right:
        if st.button("✕ 닫기", key="close_evidence"):
            st.session_state.active_evidence = None
            st.rerun()
    evidence_content(which)
    st.markdown("</div>", unsafe_allow_html=True)


# --- Screens ---
if st.session_state.page == "home":
    room_background("hallway.png")
    st.markdown("<div style='height:12vh'></div>", unsafe_allow_html=True)
    st.markdown("<h1 style='font-size:3.2rem !important;text-align:center'>CASE 307</h1>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center'>사라진 연구 기록</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center'>작은 과학적 단서들을 모아 사건을 해결하라.</p>", unsafe_allow_html=True)
    _, center, _ = st.columns([2, 1, 2])
    with center:
        if st.button("게임 시작", type="primary", use_container_width=True):
            go("intro")

elif st.session_state.page == "intro":
    room_background("laboratory.png")
    header("사건 개요", "연구소 307호에서 중요한 연구 기록이 사라졌다.")
    st.markdown('<div class="panel">사건이 발생한 시간, 연구실 근처에 있었던 사람은 단 세 명뿐이다. 용의자와 현장에 남은 과학적 단서를 조사해 범인을 찾아내자.</div>', unsafe_allow_html=True)
    suspect_info()
    if st.button("현장 조사 시작", type="primary", use_container_width=True):
        go("investigate")

elif st.session_state.page == "investigate":
    room_background("laboratory.png")
    left, right = st.columns([5, 1])
    with left:
        header("307호 연구실", "방 안의 증거를 선택해 조사하자.")
    with right:
        st.metric("확보한 증거", f"{len(st.session_state.found)} / 3")

    # Three evidence buttons stay visible on the room screen.
    st.markdown("<div style='height:10vh'></div>", unsafe_allow_html=True)
    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button("📄  증거 1\n번진 메모지", use_container_width=True):
            st.session_state.active_evidence = "ink"
    with b2:
        if st.button("🔢  증거 2\n숫자 메모", use_container_width=True):
            st.session_state.active_evidence = "age"
    with b3:
        if st.button("📏  증거 3\n길어진 금속 막대", use_container_width=True):
            st.session_state.active_evidence = "rod"

    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
    if st.session_state.active_evidence:
        evidence_overlay()
    else:
        st.markdown('<div class="panel"><h3>수사 메모</h3><p>증거 버튼을 눌러 현장에 남은 단서를 확인하자.</p><p class="muted">조사한 증거는 아래에서 체크할 수 있어.</p></div>', unsafe_allow_html=True)
        labels = [("ink", "번진 메모지"), ("age", "숫자 메모"), ("rod", "길어진 금속 막대")]
        status_cols = st.columns(3)
        for col, (key, label) in zip(status_cols, labels):
            with col:
                st.write(("✅ " if key in st.session_state.found else "⬜ ") + label)

    bottom_left, bottom_mid, bottom_right = st.columns([1, 1, 1])
    with bottom_left:
        if st.button("용의자 정보", use_container_width=True):
            st.session_state.show_suspects = not st.session_state.show_suspects
    with bottom_mid:
        if st.button("수사 메모 초기화", use_container_width=True):
            st.session_state.found = []
            st.session_state.active_evidence = None
            st.rerun()
    with bottom_right:
        if len(st.session_state.found) == 3:
            if st.button("범인 수사하기 →", type="primary", use_container_width=True):
                go("accuse")
        else:
            st.button(f"범인 수사하기 ({len(st.session_state.found)}/3)", disabled=True, use_container_width=True)

    if st.session_state.show_suspects:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        xcol, _ = st.columns([1, 7])
        with xcol:
            if st.button("✕ 닫기", key="close_suspects"):
                st.session_state.show_suspects = False
                st.rerun()
        suspect_info()
        st.markdown("</div>", unsafe_allow_html=True)

elif st.session_state.page == "accuse":
    room_background("hallway.png")
    header("최종 추리", "모든 증거를 종합해 범인을 선택하자.")
    st.markdown('<div class="panel">잉크 비교 결과, 과학 문제의 결과값, 금속 막대가 길어진 원인을 함께 생각해 보자.</div>', unsafe_allow_html=True)
    suspect_info()
    choice = st.radio("범인은 누구일까?", list(SUSPECTS.keys()), horizontal=True)
    if st.button("최종 지목", type="primary", use_container_width=True):
        st.session_state.accusation = choice
        st.session_state.page = "success" if choice == "김도윤" else "failure"
        st.rerun()

elif st.session_state.page in ("success", "failure"):
    room_background("hallway.png")
    if st.session_state.page == "success":
        header("수사 성공!", "범인은 김도윤이었다.")
        st.success("잉크 번짐은 김도윤과 박민준의 볼펜이 비슷했지만, 계산 결과 24가 나왔고 김도윤의 나이와 일치했다. 또한 금속 막대의 열팽창 가능성과 김도윤의 라이터 소지 여부를 함께 고려해 범인을 찾아냈다.")
        show_image("kim_doyoon.png", "김도윤")
    else:
        header("수사 실패", "선택한 용의자는 범인이 아니다.")
        st.error(f"{st.session_state.accusation}을(를) 범인으로 지목했지만 정답이 아니야. 증거를 다시 살펴보자.")
    if st.button("처음으로 돌아가기", type="primary", use_container_width=True):
        for key in ["found", "active_evidence", "show_suspects", "answer_age", "accusation"]:
            st.session_state.pop(key, None)
        st.session_state.page = "home"
        st.rerun()
