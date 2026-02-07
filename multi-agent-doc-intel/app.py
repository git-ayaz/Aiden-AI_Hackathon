"""
Streamlit UI for the Multi-Agent Document Intelligence System.

Run:  streamlit run app.py
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
import config
from orchestrator.coordinator import Coordinator

# ── page config ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Document Intelligence",
    page_icon="📄",
    layout="wide",
)

st.title("📄 Document Intelligence")
st.caption("Multi-agent AI system — Summary · Action Items · Open Questions · Risks")

# ── sidebar ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")
    st.text(f"Model: {config.MODEL_NAME}")

    has_key = bool(config.OPENAI_API_KEY and config.OPENAI_API_KEY != "your-openai-api-key-here")
    if has_key:
        st.success("API key configured ✓")
    else:
        st.error("Set OPENAI_API_KEY in .env")

    st.divider()
    st.markdown("**How it works**")
    st.markdown(
        "1. **Summary Agent** — reads your document\n"
        "2. **Action Agent** — extracts tasks + owners\n"
        "3. **Risk Agent** — flags questions & risks"
    )

# ── input ────────────────────────────────────────────────────────────────
SAMPLE_PATH = config.SAMPLE_DOCS_DIR / "meeting_transcript.txt"

tab_paste, tab_upload = st.tabs(["📝 Paste Text", "📁 Upload File"])

with tab_paste:
    text_input = st.text_area(
        "Paste your document here",
        height=250,
        placeholder="Meeting transcript, project brief, legal draft... (500+ words recommended)",
    )
    if st.button("Load sample document", type="secondary"):
        text_input = SAMPLE_PATH.read_text()
        st.session_state["doc_text"] = text_input
        st.rerun()

with tab_upload:
    uploaded = st.file_uploader("Upload a .txt file", type=["txt"])
    if uploaded:
        text_input = uploaded.read().decode("utf-8")

# handle sample load
if "doc_text" in st.session_state:
    text_input = st.session_state.pop("doc_text")

# ── analyze ──────────────────────────────────────────────────────────────
if st.button("🚀 Analyze Document", type="primary", disabled=not text_input):
    if not has_key:
        st.error("Please set your OPENAI_API_KEY in the `.env` file first.")
        st.stop()

    with st.spinner("Running 3 agents... (Summary → Actions → Risks)"):
        try:
            coordinator = Coordinator()
            result = coordinator.run(text_input, save=False)
        except Exception as e:
            st.error(f"Pipeline error: {e}")
            st.stop()

    # ── results ──────────────────────────────────────────────────────────
    st.divider()

    # summary
    st.subheader("📋 Summary")
    st.write(result.get("summary", "No summary generated."))

    # action items
    st.subheader(f"✅ Action Items ({len(result.get('action_items', []))})")
    actions = result.get("action_items", [])
    if actions:
        for item in actions:
            deps = ", ".join(item.get("dependencies", [])) or "None"
            owner = item.get("owner") or "Unassigned"
            deadline = item.get("deadline") or "No deadline"
            st.markdown(
                f"- **{item['task']}**  \n"
                f"  👤 {owner} · 📅 {deadline} · 🔗 Deps: {deps}"
            )
    else:
        st.info("No action items found.")

    # open questions & risks side by side
    col1, col2 = st.columns(2)

    with col1:
        questions = result.get("open_questions", [])
        st.subheader(f"❓ Open Questions ({len(questions)})")
        if questions:
            for q in questions:
                st.markdown(f"- {q}")
        else:
            st.info("No open questions found.")

    with col2:
        risks = result.get("risks", [])
        st.subheader(f"⚠️ Risks ({len(risks)})")
        if risks:
            for r in risks:
                st.markdown(f"- {r}")
        else:
            st.info("No risks found.")

    # raw JSON
    with st.expander("🔍 Raw JSON Output"):
        st.json(result)
