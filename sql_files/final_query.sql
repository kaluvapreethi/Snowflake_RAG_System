-- Replace the question string with anything you want to ask
WITH my_question AS (
    SELECT 'What does Major Dan Ridgeway tell us about?' AS q
),

-- Step 1: embed the question using the same model
query_vector AS (
    SELECT
        q,
        SNOWFLAKE.CORTEX.EMBED_TEXT_768('e5-base-v2', q) AS qvec
    FROM my_question
),

-- Step 2: find the top 5 most similar chunks
top_chunks AS (
    SELECT
        ce.book_title,
        ce.chunk_text,
        VECTOR_COSINE_SIMILARITY(ce.embedding, qv.qvec) AS score
    FROM vectors.chunk_embeddings_cortex ce
    CROSS JOIN query_vector qv
    ORDER BY score DESC
    LIMIT 5
),

-- Step 3: combine chunks into one block of context text
context_built AS (
    SELECT
        LISTAGG(
            '[' || book_title || ']: ' || chunk_text,
            '\n\n'
        ) WITHIN GROUP (ORDER BY score DESC) AS context_text
    FROM top_chunks
),

-- Step 4: send context + question to the LLM and get an answer
final AS (
    SELECT
        SNOWFLAKE.CORTEX.COMPLETE(
            'mistral-7b',
            CONCAT(
                'Answer the question using ONLY the context below. ',
                'Cite the book name when referencing it. ',
                'If the context does not contain the answer, say so.\n\n',
                'CONTEXT:\n', c.context_text,
                '\n\nQUESTION: ', q.q,
                '\n\nANSWER:'
            )
        ) AS answer
    FROM context_built c
    CROSS JOIN my_question q
)

SELECT answer FROM final;