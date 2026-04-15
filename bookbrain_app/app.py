# app.py
import streamlit as st
import pandas as pd
from rag_engine import ask_rag, get_pipeline_stats 
import matplotlib
st.set_page_config(
    page_title="BookBrain",
    page_icon="📚",
    layout="wide"
)

# ── Sidebar ──────────────────────────────────────────────
with st.sidebar:
    st.title("BookBrain")
    st.caption("RAG over your book summaries")
    st.divider()

    top_k = st.slider("Chunks to retrieve", min_value=1, max_value=10, value=5)
    show_chunks = st.toggle("Show retrieved chunks", value=True)
    show_scores = st.toggle("Show similarity scores", value=True)

    st.divider()
    if st.button("Pipeline stats"):
        st.session_state["show_stats"] = True

# ── Main area ─────────────────────────────────────────────
st.title("Ask your books a question")

question = st.text_input(
    label="Question",
    placeholder="What does Atomic Habits say about habit loops?",
    label_visibility="collapsed"
)

col_ask, col_clear = st.columns([1, 5])
with col_ask:
    ask_clicked = st.button("Ask", type="primary", use_container_width=True)
with col_clear:
    if st.button("Clear", use_container_width=False):
        st.session_state.pop("last_result", None)
        st.rerun()

# ── Pipeline stats panel ──────────────────────────────────
if st.session_state.get("show_stats"):
    with st.expander("Pipeline stats", expanded=True):
        with st.spinner("Querying Snowflake..."):
            stats = get_pipeline_stats()

        m1, m2 = st.columns(2)
        m1.metric("Books indexed", stats["book_count"])
        m2.metric("Total chunks", stats["chunk_count"])

        df = pd.DataFrame(stats["per_book"])
        st.bar_chart(df.set_index("book")["chunks"])

    st.session_state["show_stats"] = False

# ── RAG query flow ────────────────────────────────────────
# if ask_clicked and question.strip():
#     with st.spinner("Retrieving relevant passages..."):
#         chunks = retrieve_chunks(question, top_k=top_k)

#     with st.spinner("Generating answer..."):
#         answer = generate_answer(question, chunks)

#     st.session_state["last_result"] = {
#         "question": question,
#         "answer":   answer,
#         "chunks":   chunks,
#     }

if ask_clicked and question.strip():
    with st.spinner("Thinking inside Snowflake..."):
        result_data = ask_rag(question, top_k=top_k)

    st.session_state["last_result"] = {
        "question": question,
        "answer":   result_data["answer"],
        "chunks":   result_data["chunks"],
    }

# ── Display result ────────────────────────────────────────
if result := st.session_state.get("last_result"):

    st.subheader("Answer")
    st.markdown(result["answer"])

    if show_chunks:
        st.subheader("Retrieved chunks")

        for i, chunk in enumerate(result["chunks"]):
            score_badge = f"`{chunk['score']}`" if show_scores else ""
            with st.expander(
                f"{i+1}. {chunk['book_title']}  {score_badge}",
                expanded=(i == 0)
            ):
                st.caption(f"Chunk  · similarity {chunk['score']}") #{chunk['chunk_idx']}
                st.markdown(chunk["chunk_text"])

                # similarity score bar
                if show_scores:
                    st.progress(
                        value=float(chunk["score"]),
                        text=f"Cosine similarity: {chunk['score']}"
                    )

    # ── Similarity table ──────────────────────────────────
    if show_scores:
        st.subheader("Score breakdown")
        df = pd.DataFrame([
            {"Book": c["book_title"],  "Score": c["score"]} #"Chunk": c["chunk_idx"],
            for c in result["chunks"]
        ])
        st.dataframe(
            df.style.background_gradient(subset=["Score"], cmap="Blues"),
            use_container_width=True,
            hide_index=True,
        )