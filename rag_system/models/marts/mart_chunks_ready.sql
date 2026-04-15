-- models/marts/mart_chunks_ready.sql
{{ config(schema='marts', materialized='table') }}

SELECT
    chunk_id,
    doc_id,
    book_title,
    chunk_idx,
    chunk_text,
    chunk_length,
    -- add a prefix to help the embedding model understand context
    CONCAT('Book: ', book_title, ' | ', chunk_text) AS embedding_input,
    created_at
FROM {{ ref('doc_chunks') }}
ORDER BY book_title, chunk_idx