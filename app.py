
import streamlit as st
import time
import html
import requests

from agents import (
    build_reader_agent,
    build_search_agent,
    writer_chain,
    critic_chain
)

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: #e8e4dc;
}

.stApp {
    background: #0a0a0f;
    background-image:
        radial-gradient(ellipse 80% 50% at 20% -10%, rgba(255,140,50,0.12), transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 110%, rgba(255,80,30,0.08), transparent 55%);
}

#MainMenu, footer, header { visibility: hidden; }

.block-container {
    padding: 2rem 3rem 4rem;
    max-width: 1200px;
}

.hero {
    text-align: center;
    padding: 3.5rem 0 2.5rem;
}

.hero-eyebrow {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: #ff8c32;
    margin-bottom: 1rem;
}

.hero h1 {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.8rem, 6vw, 5rem);
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.03em;
    color: #f0ebe0;
    margin: 0 0 1rem;
}

.hero h1 span { color: #ff8c32; }

.hero-sub {
    font-size: 1.05rem;
    font-weight: 300;
    color: #a09890;
    max-width: 520px;
    margin: 0 auto;
    line-height: 1.65;
}

.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,140,50,0.3), transparent);
    margin: 2rem 0;
}

.input-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,140,50,0.15);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
}

.stTextInput > div > div > input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,140,50,0.25) !important;
    border-radius: 10px !important;
    color: #f0ebe0 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
}

.stTextInput > label {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    color: #ff8c32 !important;
}

.stButton > button {
    background: linear-gradient(135deg, #ff8c32, #ff5a1a) !important;
    color: #0a0a0f !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.7rem 2.2rem !important;
    width: 100%;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 28px rgba(255,140,50,0.4) !important;
}

.step-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 1rem;
}

.step-card.active {
    border-color: rgba(255,140,50,0.5);
    background: rgba(255,140,50,0.05);
}

.step-card.done {
    border-color: rgba(80,200,120,0.35);
    background: rgba(80,200,120,0.04);
}

.step-card.failed {
    border-color: rgba(255,80,80,0.5);
    background: rgba(255,80,80,0.04);
}

.step-header {
    display: flex;
    align-items: center;
    gap: 0.8rem;
}

.step-num {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    color: #ff8c32;
}

.step-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: #f0ebe0;
}

.step-status {
    margin-left: auto;
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
}

.status-waiting { color: #777; }
.status-running { color: #ff8c32; }
.status-done { color: #50c878; }
.status-failed { color: #ff6464; }

.step-description {
    font-size: 0.82rem;
    color: #706860;
    margin-top: 0.4rem;
}

.section-heading {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #f0ebe0;
    margin: 2rem 0 1rem;
}

.result-panel-title {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #ff8c32;
    margin-bottom: 1rem;
}

.report-panel, .feedback-panel {
    background: rgba(255,255,255,0.025);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1rem;
}

.report-panel { border: 1px solid rgba(255,140,50,0.2); }
.feedback-panel { border: 1px solid rgba(80,200,120,0.2); }

.panel-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    margin-bottom: 1.2rem;
    padding-bottom: 0.7rem;
}

.panel-label.orange {
    color: #ff8c32;
    border-bottom: 1px solid rgba(255,140,50,0.15);
}

.panel-label.green {
    color: #50c878;
    border-bottom: 1px solid rgba(80,200,120,0.15);
}

.notice {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: #605850;
    text-align: center;
    margin-top: 3rem;
    letter-spacing: 0.08em;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# CONSTANTS
# ============================================================

STEPS = ["search", "reader", "writer", "critic"]

STEP_DETAILS = {
    "search": ("01", "Search Agent", "Gathers recent web information"),
    "reader": ("02", "Reader Agent", "Scrapes and extracts deep content"),
    "writer": ("03", "Writer Chain", "Drafts the research report"),
    "critic": ("04", "Critic Chain", "Reviews and scores the report")
}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def extract_text(value):
    """Extract text from common LangChain response formats."""

    if isinstance(value, str):
        return value

    if hasattr(value, "content"):
        content = value.content

        if isinstance(content, str):
            return content

        if isinstance(content, list):
            parts = []

            for item in content:
                if isinstance(item, dict):
                    parts.append(str(item.get("text", item)))
                else:
                    parts.append(str(item))

            return "\n".join(parts)

        return str(content)

    return str(value)


def get_last_message_text(response):
    """Get the last message from a LangGraph response."""

    if not isinstance(response, dict):
        raise RuntimeError("Agent returned an unexpected response format.")

    messages = response.get("messages", [])

    if not messages:
        raise RuntimeError("Agent returned no messages.")

    return extract_text(messages[-1]).strip()


def check_search_failure(text):
    """
    Detect explicit tool/network errors.
    The search tool should return errors with an ERROR: prefix.
    """

    error_markers = [
        "ERROR:",
        "TAVILY_CONNECTION_ERROR:",
        "TAVILY_TIMEOUT:",
        "WEB_SEARCH_FAILED:"
    ]

    text_upper = text.upper()

    return any(marker in text_upper for marker in error_markers)


def update_step(placeholders, step, state):
    """Update an individual pipeline card immediately."""

    num, title, description = STEP_DETAILS[step]

    status_map = {
        "waiting": ("WAITING", "status-waiting", ""),
        "running": ("● RUNNING", "status-running", "active"),
        "done": ("✓ DONE", "status-done", "done"),
        "failed": ("✕ FAILED", "status-failed", "failed")
    }

    label, status_class, card_class = status_map[state]

    placeholders[step].markdown(f"""
    <div class="step-card {card_class}">
        <div class="step-header">
            <span class="step-num">{num}</span>
            <span class="step-title">{title}</span>
            <span class="step-status {status_class}">{label}</span>
        </div>
        <div class="step-description">{description}</div>
    </div>
    """, unsafe_allow_html=True)


def reset_pipeline():
    st.session_state.results = {}
    st.session_state.running = True
    st.session_state.done = False
    st.session_state.pipeline_error = None
    st.session_state.failed_step = None


# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "results": {},
    "running": False,
    "done": False,
    "pipeline_error": None,
    "failed_step": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# HERO SECTION
# ============================================================

st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Multi-Agent AI System</div>
    <h1>Research<span>Mind</span></h1>
    <p class="hero-sub">
        Four specialized AI agents collaborate — searching, scraping,
        writing, and critiquing — to deliver a polished research report
        on any topic.
    </p>
</div>
<div class="divider"></div>
""", unsafe_allow_html=True)


# ============================================================
# INPUT AND PIPELINE LAYOUT
# ============================================================

col_input, col_spacer, col_pipeline = st.columns([5, 0.5, 4])

with col_input:

    st.markdown('<div class="input-card">', unsafe_allow_html=True)

    topic = st.text_input(
        "Research Topic",
        placeholder="e.g. Quantum computing breakthroughs in 2025",
        key="topic_input"
    )

    run_btn = st.button(
        "⚡ Run Research Pipeline",
        use_container_width=True,
        disabled=st.session_state.running
    )

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
    <div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-bottom:1.5rem;">
        <span style="font-family:'DM Mono',monospace;font-size:0.68rem;color:#605850;">
            TRY →
        </span>
    </div>
    """, unsafe_allow_html=True)

    examples = [
        "LLM agents 2025",
        "CRISPR gene editing",
        "Fusion energy progress"
    ]

    for example in examples:
        st.markdown(
            f"""
            <span style="
                display:inline-block;
                background:rgba(255,255,255,0.04);
                border:1px solid rgba(255,255,255,0.08);
                border-radius:6px;
                padding:0.25rem 0.7rem;
                font-size:0.75rem;
                color:#a09890;
                margin:0.2rem;
            ">{html.escape(example)}</span>
            """,
            unsafe_allow_html=True
        )


# ============================================================
# PIPELINE STATUS PLACEHOLDERS
# ============================================================

with col_pipeline:

    st.markdown(
        '<div class="section-heading">Pipeline</div>',
        unsafe_allow_html=True
    )

    step_placeholders = {}

    for step in STEPS:
        step_placeholders[step] = st.empty()

        if step in st.session_state.results:
            initial_state = "done"
        elif st.session_state.failed_step == step:
            initial_state = "failed"
        else:
            initial_state = "waiting"

        update_step(step_placeholders, step, initial_state)


# ============================================================
# START PIPELINE
# ============================================================

if run_btn:

    if not topic.strip():
        st.warning("Please enter a research topic first.")

    else:
        reset_pipeline()
        st.rerun()


# ============================================================
# EXECUTE FOUR AGENTS
# ============================================================

if st.session_state.running:

    results = st.session_state.results
    topic_val = st.session_state.topic_input.strip()

    try:

        # ----------------------------------------------------
        # STEP 1: SEARCH AGENT
        # ----------------------------------------------------

        st.session_state.failed_step = "search"
        update_step(step_placeholders, "search", "running")

        with st.spinner("🔍 Search Agent is searching the web..."):

            search_agent = build_search_agent()

            search_response = search_agent.invoke({
                "messages": [
                    (
                        "user",
                        f"Find recent, reliable and detailed information "
                        f"about: {topic_val}"
                    )
                ]
            })

            search_text = get_last_message_text(search_response)

            if not search_text:
                raise RuntimeError("Search Agent returned empty results.")

            if check_search_failure(search_text):
                raise RuntimeError(
                    "Web search failed. Check your Tavily API key "
                    "and internet/DNS connection."
                )

            results["search"] = search_text
            st.session_state.results = dict(results)

        update_step(step_placeholders, "search", "done")


        # ----------------------------------------------------
        # STEP 2: READER AGENT
        # ----------------------------------------------------

        st.session_state.failed_step = "reader"
        update_step(step_placeholders, "reader", "running")

        with st.spinner("📄 Reader Agent is scraping resources..."):

            reader_agent = build_reader_agent()

            reader_response = reader_agent.invoke({
                "messages": [
                    (
                        "user",
                        f"Based on these search results about '{topic_val}', "
                        f"select a relevant URL and scrape it for detailed "
                        f"content.\n\nSearch Results:\n{results['search'][:800]}"
                    )
                ]
            })

            reader_text = get_last_message_text(reader_response)

            if not reader_text:
                raise RuntimeError("Reader Agent returned empty content.")

            results["reader"] = reader_text
            st.session_state.results = dict(results)

        update_step(step_placeholders, "reader", "done")


        # ----------------------------------------------------
        # STEP 3: WRITER CHAIN
        # ----------------------------------------------------

        st.session_state.failed_step = "writer"
        update_step(step_placeholders, "writer", "running")

        with st.spinner("✍️ Writer is drafting your research report..."):

            research_combined = (
                f"SEARCH RESULTS:\n{results['search']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
            )

            writer_response = writer_chain.invoke({
                "topic": topic_val,
                "research": research_combined
            })

            writer_text = extract_text(writer_response).strip()

            if not writer_text:
                raise RuntimeError(
                    "Writer Chain failed to generate the report."
                )

            results["writer"] = writer_text
            st.session_state.results = dict(results)

        update_step(step_placeholders, "writer", "done")


        # ----------------------------------------------------
        # STEP 4: CRITIC CHAIN
        # ----------------------------------------------------

        st.session_state.failed_step = "critic"
        update_step(step_placeholders, "critic", "running")

        with st.spinner("🧐 Critic is reviewing your report..."):

            critic_response = critic_chain.invoke({
                "report": results["writer"]
            })

            critic_text = extract_text(critic_response).strip()

            if not critic_text:
                raise RuntimeError(
                    "Critic Chain failed to generate feedback."
                )

            results["critic"] = critic_text
            st.session_state.results = dict(results)

        update_step(step_placeholders, "critic", "done")


        # ----------------------------------------------------
        # PIPELINE COMPLETED
        # ----------------------------------------------------

        st.session_state.running = False
        st.session_state.done = True
        st.session_state.failed_step = None
        st.session_state.pipeline_error = None

        st.rerun()


    # ========================================================
    # ERROR HANDLING
    # ========================================================

    except requests.exceptions.ConnectionError:

        failed = st.session_state.failed_step

        if failed:
            update_step(step_placeholders, failed, "failed")

        st.session_state.running = False
        st.session_state.done = False
        st.session_state.pipeline_error = (
            "Network connection failed. Check your internet connection "
            "and DNS settings. If the error mentions api.tavily.com, "
            "check Tavily connectivity."
        )

        st.rerun()

    except requests.exceptions.Timeout:

        failed = st.session_state.failed_step

        if failed:
            update_step(step_placeholders, failed, "failed")

        st.session_state.running = False
        st.session_state.done = False
        st.session_state.pipeline_error = (
            "The request timed out. Please try again."
        )

        st.rerun()

    except Exception as error:

        failed = st.session_state.failed_step

        if failed:
            update_step(step_placeholders, failed, "failed")

        st.session_state.running = False
        st.session_state.done = False
        st.session_state.pipeline_error = str(error)

        st.rerun()


# ============================================================
# RESULTS DISPLAY
# ============================================================

results = st.session_state.results

if st.session_state.pipeline_error:

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.error(
        f"⚠️ Research pipeline stopped: "
        f"{st.session_state.pipeline_error}"
    )

    st.caption(
        "Any successfully completed agent outputs are preserved below."
    )

    if st.button("🔄 Retry Research Pipeline"):

        reset_pipeline()
        st.rerun()


if results:

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Research Results</div>',
        unsafe_allow_html=True
    )

    # Search results
    if "search" in results:

        with st.expander("🔍 Search Results", expanded=False):

            st.markdown(
                '<div class="result-panel-title">Search Agent Output</div>',
                unsafe_allow_html=True
            )

            st.text(results["search"])


    # Reader results
    if "reader" in results:

        with st.expander("📄 Scraped Content", expanded=False):

            st.markdown(
                '<div class="result-panel-title">Reader Agent Output</div>',
                unsafe_allow_html=True
            )

            st.text(results["reader"])


    # Final report
    if "writer" in results:

        st.markdown("""
        <div class="report-panel">
            <div class="panel-label orange">
                📝 Final Research Report
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(results["writer"])

        st.download_button(
            label="⬇ Download Report (.md)",
            data=results["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown"
        )


    # Critic feedback
    if "critic" in results:

        st.markdown("""
        <div class="feedback-panel">
            <div class="panel-label green">
                🧐 Critic Feedback
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(results["critic"])


# ============================================================
# FOOTER
# ============================================================

st.markdown("""
<div class="notice">
    ResearchMind · Powered by LangChain Multi-Agent Pipeline
    · Built with Streamlit
</div>
""", unsafe_allow_html=True)


