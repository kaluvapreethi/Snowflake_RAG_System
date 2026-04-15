# rag_engine.py  — Cortex version, no OpenAI needed
import snowflake.connector
import streamlit as st

@st.cache_resource
def get_snowflake_conn():
    cfg = st.secrets["snowflake"]
    return snowflake.connector.connect(
        account=cfg["account"],
        user=cfg["user"],
        password=cfg["password"],
        warehouse=cfg["warehouse"],
        database=cfg["database"],
        schema=cfg["schema"],
    )

def ask_rag(question: str, top_k: int = 5) -> dict:
    """
    Runs the full RAG pipeline inside Snowflake using Cortex.
    Returns the answer AND the retrieved chunks for display.
    """
    conn = get_snowflake_conn()
    cur = conn.cursor()

    # Step 1: get the top chunks (for display in Streamlit)
    safe_q = question.replace("'", "\\'")

    cur.execute(f"""
        WITH query_vector AS (
            SELECT SNOWFLAKE.CORTEX.EMBED_TEXT_768('e5-base-v2', '{safe_q}') AS qvec
        )
        SELECT
            ce.book_title,
            ce.chunk_text,
            VECTOR_COSINE_SIMILARITY(ce.embedding, qv.qvec) AS score
        FROM vectors.chunk_embeddings_cortex ce
        CROSS JOIN query_vector qv
        ORDER BY score DESC
        LIMIT {top_k}
    """)
    rows = cur.fetchall()
    chunks = [
        {"book_title": r[0], "chunk_text": r[1], "score": round(float(r[2]), 4)}
        for r in rows
    ]

    # Step 2: generate the answer using Cortex COMPLETE
    context = "\n\n".join([
        f"[{c['book_title']}]: {c['chunk_text']}"
        for c in chunks
    ])
    context_escaped = context.replace("'", "\\'")

    cur.execute(f"""
        SELECT SNOWFLAKE.CORTEX.COMPLETE(
            'mistral-7b',
            'Answer using ONLY the context. Cite the book name.\n\n' ||
            'CONTEXT:\n{context_escaped}\n\n' ||
            'QUESTION: {safe_q}\n\nANSWER:'
        )
    """)
    answer = cur.fetchone()[0]

    return {"answer": answer, "chunks": chunks}


def get_pipeline_stats() -> dict:
    conn = get_snowflake_conn()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(DISTINCT book_title) FROM vectors.chunk_embeddings_cortex")
    book_count = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM vectors.chunk_embeddings_cortex")
    chunk_count = cur.fetchone()[0]

    cur.execute("""
        SELECT book_title, COUNT(*) as chunks
        FROM vectors.chunk_embeddings_cortex
        GROUP BY book_title ORDER BY chunks DESC
    """)
    per_book = cur.fetchall()

    return {
        "book_count":  book_count,
        "chunk_count": chunk_count,
        "per_book":    [{"book": r[0], "chunks": r[1]} for r in per_book],
    }