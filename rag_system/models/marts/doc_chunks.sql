-- models/marts/doc_chunks.sql
{{ config(schema='marts', materialized='table') }}

WITH source AS (
    SELECT * FROM {{ ref('stg_documents') }}
),

-- generate chunk numbers: 0, 1, 2, ... up to doc length / 400
chunk_numbers AS (
   SELECT
    s.doc_id,
    s.book_title,
    s.clean_text,
    s.char_count,
    -- Subtract 1 to start your index at 0 (useful for math/offsetting)
    ROW_NUMBER() OVER (PARTITION BY s.doc_id ORDER BY (SELECT NULL)) - 1 AS chunk_idx
FROM source s
-- Join a row generator to create potential slots for chunks
JOIN TABLE(GENERATOR(ROWCOUNT => 50)) 
-- The filter logic ensures we only create as many rows as the text length requires

),

chunk_fil as(SELECT 
    doc_id,
    book_title,
    chunk_idx,
    clean_text,
    -- Extract 400 characters starting at the right offset
    SUBSTR(clean_text, (chunk_idx * 400) + 1, 400) AS chunk_text
FROM chunk_numbers
WHERE chunk_idx * 400 < char_count),

chunks AS (
    SELECT
        doc_id,
        book_title,
        chunk_idx,
        -- 500 chars with 100-char overlap (slide by 400)
        chunk_text,
        (chunk_idx * 400) + 1                           AS char_start,
        LEAST((chunk_idx * 400) + 400, LENGTH(clean_text)) AS char_end
    FROM chunk_fil
)

SELECT
    {{ dbt_utils.generate_surrogate_key(['doc_id', 'chunk_idx']) }} AS chunk_id,
    doc_id,
    book_title,
    chunk_idx,
    chunk_text,
    LENGTH(chunk_text) AS chunk_length,
    char_start,
    char_end,
    CURRENT_TIMESTAMP() AS created_at
FROM chunks
WHERE LENGTH(TRIM(chunk_text)) > 30