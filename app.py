"""
ResearchForge — Streamlit UI for the multi-agent research pipeline
(pipeline.py / agents.py)

Run with:
    streamlit run app.py

Place this file (and the .streamlit/config.toml folder) inside
MAS_RESEARCH_AGENT/, next to pipeline.py, agents.py, tools.py, .env
"""

import streamlit as st

from agents import build_reader_agent, build_search_agent, writer_chain, crtic_chain

# ==========================================================================
# PAGE CONFIG
# ==========================================================================
st.set_page_config(
    page_title="ResearchForge — Multi-Agent AI System",
    page_icon="🧠",
    layout="wide",
)

# ==========================================================================
# DESIGN SYSTEM — CSS
# ==========================================================================
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

        :root {
            --bg: #0a0a0f;
            --bg-glow: radial-gradient(60% 50% at 50% 0%, rgba(255,106,61,0.14) 0%, rgba(10,10,15,0) 70%);
            --card: #131319;
            --card-border: #232330;
            --card-border-hover: #33333f;
            --text: #f5f5f7;
            --text-muted: #8b8b98;
            --accent-1: #ff6a3d;
            --accent-2: #ffb238;
            --gradient: linear-gradient(120deg, var(--accent-1) 0%, var(--accent-2) 100%);
            --success: #34d399;
        }

        /* ---------- base ---------- */
        html, body, [data-testid="stAppViewContainer"] {
            background: var(--bg) !important;
            background-image: var(--bg-glow) !important;
            background-repeat: no-repeat !important;
            color: var(--text) !important;
            font-family: 'Inter', sans-serif !important;
        }
        [data-testid="stHeader"] { background: transparent !important; }
        #MainMenu, footer, [data-testid="stDecoration"] { visibility: hidden; }
        .block-container { padding-top: 2.2rem !important; max-width: 1180px; }

        h1, h2, h3, h4 { font-family: 'Space Grotesk', sans-serif !important; }

        /* ---------- hero ---------- */
        .eyebrow {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.28em;
            color: var(--accent-1);
            text-align: center;
            margin-bottom: 0.6rem;
        }
        .hero-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 4.2rem;
            font-weight: 700;
            text-align: center;
            line-height: 1.02;
            letter-spacing: -0.02em;
            margin: 0;
        }
        .hero-title .accent {
            background: var(--gradient);
            -webkit-background-clip: text;
            background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-sub {
            text-align: center;
            color: var(--text-muted);
            font-size: 1.02rem;
            max-width: 640px;
            margin: 1.1rem auto 0 auto;
            line-height: 1.6;
        }
        .hero-divider {
            height: 1px;
            background: linear-gradient(90deg, transparent, var(--card-border), transparent);
            margin: 2.6rem 0 2rem 0;
        }

        /* ---------- field labels / chips ---------- */
        .field-label {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 0.7rem;
            font-weight: 600;
            letter-spacing: 0.18em;
            color: var(--accent-1);
            margin: 0 0 0.5rem 0.1rem;
        }
        /* ---------- text input ---------- */
        [data-testid="stTextInput"] input {
            background: var(--card) !important;
            border: 1px solid var(--card-border) !important;
            border-radius: 12px !important;
            color: var(--text) !important;
            padding: 0.85rem 1rem !important;
            font-size: 0.98rem !important;
        }
        [data-testid="stTextInput"] input:focus {
            border-color: var(--accent-1) !important;
            box-shadow: 0 0 0 3px rgba(255,106,61,0.15) !important;
        }
        [data-testid="stTextInput"] input::placeholder { color: #5c5c68 !important; }

        /* ---------- buttons ---------- */
        .stButton > button {
            border-radius: 12px !important;
            font-family: 'Space Grotesk', sans-serif !important;
            font-weight: 600 !important;
            border: 1px solid var(--card-border) !important;
            transition: all 0.15s ease !important;
        }
        button[kind="primary"] {
            background: var(--gradient) !important;
            border: none !important;
            color: #150a04 !important;
            padding: 0.8rem 1rem !important;
            font-size: 1rem !important;
            box-shadow: 0 8px 24px rgba(255,106,61,0.28);
        }
        button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 10px 28px rgba(255,106,61,0.4);
        }
        button[kind="secondary"] {
            background: var(--card) !important;
            color: var(--text-muted) !important;
            font-size: 0.8rem !important;
            padding: 0.45rem 0.7rem !important;
        }
        button[kind="secondary"]:hover {
            border-color: var(--accent-1) !important;
            color: var(--text) !important;
        }

        /* ---------- pipeline panel ---------- */
        .pipe-heading {
            font-size: 1rem;
            font-weight: 700;
            margin: 0 0 1rem 0.1rem;
        }
        .pipe-card {
            background: var(--card);
            border: 1px solid var(--card-border);
            border-left: 3px solid var(--card-border);
            border-radius: 10px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.7rem;
            transition: all 0.2s ease;
        }
        .pipe-card.running {
            border-left-color: var(--accent-1);
            box-shadow: 0 0 0 1px rgba(255,106,61,0.15);
        }
        .pipe-card.done { border-left-color: var(--success); }
        .pipe-card.error { border-left-color: #f87171; }
        .pipe-card-top {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 0.25rem;
        }
        .pipe-num {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 0.7rem;
            font-weight: 600;
            color: var(--text-muted);
        }
        .pipe-title {
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 600;
            font-size: 0.9rem;
            flex-grow: 1;
        }
        .pipe-badge {
            font-size: 0.62rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            padding: 0.18rem 0.5rem;
            border-radius: 20px;
            color: var(--text-muted);
            background: rgba(255,255,255,0.05);
        }
        .pipe-badge.running {
            color: var(--accent-1);
            background: rgba(255,106,61,0.12);
            animation: pulse 1.4s ease-in-out infinite;
        }
        .pipe-badge.done { color: var(--success); background: rgba(52,211,153,0.12); }
        .pipe-badge.error { color: #f87171; background: rgba(248,113,113,0.12); }
        @keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.55; } }
        .pipe-desc { font-size: 0.8rem; color: var(--text-muted); margin: 0; line-height: 1.4; }

        /* ---------- tabs (results) ---------- */
        [data-testid="stTabs"] button {
            font-family: 'Space Grotesk', sans-serif !important;
            font-weight: 600 !important;
            color: var(--text-muted) !important;
        }
        [data-testid="stTabs"] button[aria-selected="true"] {
            color: var(--accent-1) !important;
        }
        [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
            background: var(--gradient) !important;
        }

        /* ---------- markdown result blocks ---------- */
        [data-testid="stMarkdownContainer"] {
            color: var(--text);
        }

        hr { border-color: var(--card-border) !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================================================
# SESSION STATE
# ==========================================================================
if "state" not in st.session_state:
    st.session_state.state = {}
if "statuses" not in st.session_state:
    st.session_state.statuses = ["pending"] * 4
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""

PIPELINE_STEPS = [
    {"title": "Search Agent", "desc": "Gathers recent, reliable web information"},
    {"title": "Reader Agent", "desc": "Scrapes and extracts deep content"},
    {"title": "Writer Chain", "desc": "Drafts the research report"},
    {"title": "Critic Chain", "desc": "Reviews and critiques the draft"},
]

BADGE_TEXT = {"pending": "PENDING", "running": "RUNNING", "done": "✓ DONE", "error": "✕ ERROR"}


def render_pipeline(container, statuses):
    # NOTE: every line below is flush-left with no leading whitespace.
    # Streamlit's markdown renderer treats 4+ leading spaces as a code
    # block, which would otherwise turn cards 2-4 into literal text.
    cards = []
    for i, step in enumerate(PIPELINE_STEPS):
        status = statuses[i]
        card = (
            f'<div class="pipe-card {status}">'
            f'<div class="pipe-card-top">'
            f'<span class="pipe-num">#{i + 1:02d}</span>'
            f'<span class="pipe-title">{step["title"]}</span>'
            f'<span class="pipe-badge {status}">{BADGE_TEXT[status]}</span>'
            f'</div>'
            f'<p class="pipe-desc">{step["desc"]}</p>'
            f'</div>'
        )
        cards.append(card)

    panel_html = (
        '<div class="pipe-panel">'
        '<p class="pipe-heading">Pipeline</p>'
        + "".join(cards)
        + "</div>"
    )
    container.markdown(panel_html, unsafe_allow_html=True)


# ==========================================================================
# HERO
# ==========================================================================
st.markdown('<p class="eyebrow">MULTI-AGENT AI SYSTEM</p>', unsafe_allow_html=True)
st.markdown('<h1 class="hero-title">Research<span class="accent">Forge</span></h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-sub">Four specialized AI agents collaborate — searching, scraping, '
    "writing, and critiquing — to deliver a polished research report on any topic.</p>",
    unsafe_allow_html=True,
)
st.markdown('<div class="hero-divider"></div>', unsafe_allow_html=True)

# ==========================================================================
# MAIN LAYOUT
# ==========================================================================
left, right = st.columns([1.6, 1], gap="large")

with left:
    st.markdown('<p class="field-label">RESEARCH TOPIC</p>', unsafe_allow_html=True)
    topic = st.text_input(
        "Research topic",
        key="topic_input",
        label_visibility="collapsed",
        placeholder="e.g. Impact of quantum computing on cryptography",
    )
    run_clicked = st.button("⚡  Run Research Pipeline", type="primary", use_container_width=True)

with right:
    pipe_container = st.empty()
    render_pipeline(pipe_container, st.session_state.statuses)

results_area = st.container()

# ==========================================================================
# PIPELINE EXECUTION
# ==========================================================================
if run_clicked:
    if not topic or not topic.strip():
        st.warning("Please enter a topic before running the pipeline.")
    else:
        topic = topic.strip()
        state = {}
        statuses = ["pending"] * 4
        render_pipeline(pipe_container, statuses)

        try:
            # ---- Step 1: Search Agent ----
            statuses[0] = "running"
            render_pipeline(pipe_container, statuses)
            search_agent = build_search_agent()
            search_result = search_agent.invoke(
                {"messages": [("user", f"return recent, reliable and detailed information about : {topic}")]}
            )
            state["search_result"] = search_result["messages"][-1].content
            statuses[0] = "done"
            render_pipeline(pipe_container, statuses)

            # ---- Step 2: Reader Agent ----
            statuses[1] = "running"
            render_pipeline(pipe_container, statuses)
            reader_agent = build_reader_agent()
            reader_result = reader_agent.invoke(
                {
                    "messages": [
                        (
                            "user",
                            f"Based on the following search result about : '{topic}',"
                            f"Pick the most relevant URLs and scrape it for deeper content.\n\n"
                            f"Search Result: \n{state['search_result'][:800]}",
                        )
                    ]
                }
            )
            state["scraped_content"] = reader_result["messages"][-1].content
            statuses[1] = "done"
            render_pipeline(pipe_container, statuses)

            # ---- Step 3: Writer Chain ----
            statuses[2] = "running"
            render_pipeline(pipe_container, statuses)
            research_combined = (
                f"SEARCH RESULT : \n {state['search_result']} \n"
                f"SCRAPED CONTENT : \n {state['scraped_content']} \n"
            )
            state["report"] = writer_chain.invoke({"topic": topic, "research": research_combined})
            statuses[2] = "done"
            render_pipeline(pipe_container, statuses)

            # ---- Step 4: Critic Chain ----
            statuses[3] = "running"
            render_pipeline(pipe_container, statuses)
            state["feedback"] = crtic_chain.invoke({"report": state["report"]})
            statuses[3] = "done"
            render_pipeline(pipe_container, statuses)

            st.session_state.state = state
            st.session_state.statuses = statuses
            st.toast("Pipeline finished successfully", icon="✅")

        except Exception as e:
            failed_idx = statuses.index("running") if "running" in statuses else 0
            statuses[failed_idx] = "error"
            render_pipeline(pipe_container, statuses)
            st.session_state.statuses = statuses
            st.error(f"Pipeline failed at step #{failed_idx + 1}: {e}")

# ==========================================================================
# RESULTS
# ==========================================================================
if st.session_state.state:
    state = st.session_state.state
    with results_area:
        st.markdown('<div class="hero-divider"></div>', unsafe_allow_html=True)
        st.markdown('<p class="field-label">RESULTS</p>', unsafe_allow_html=True)

        tabs = st.tabs(["🔍  Search Result", "📄  Scraped Content", "📝  Report", "🧐  Critic Feedback"])
        with tabs[0]:
            st.markdown(state.get("search_result", "—"))
        with tabs[1]:
            st.markdown(state.get("scraped_content", "—"))
        with tabs[2]:
            st.markdown(state.get("report", "—"))
        with tabs[3]:
            st.markdown(state.get("feedback", "—"))

        if state.get("report"):
            st.download_button(
                "⬇️  Download Report (Markdown)",
                data=str(state["report"]),
                file_name="research_report.md",
                mime="text/markdown",
            )