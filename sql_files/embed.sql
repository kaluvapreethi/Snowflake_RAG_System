-- Run this once to create a new embeddings table using Cortex
CREATE OR REPLACE TABLE vectors.chunk_embeddings_cortex AS
SELECT
    chunk_id,
    doc_id,
    book_title,
    chunk_idx,
    chunk_text,
    embedding_input,
    SNOWFLAKE.CORTEX.EMBED_TEXT_768(
        'e5-base-v2',           -- free model built into Snowflake
        embedding_input         -- the "Book: Title | chunk text" column from your mart
    ) AS embedding              -- stores as VECTOR(FLOAT, 768)
FROM bookbrain.RAW_marts.mart_chunks_ready;

-- Should show rows with a vector in the embedding column
SELECT
    chunk_id,
    book_title,
    chunk_text,
    embedding
FROM vectors.chunk_embeddings_cortex;

LIMIT 5;
