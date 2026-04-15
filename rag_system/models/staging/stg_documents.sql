-- models/staging/stg_documents.sql
{{ config(schema='staging', materialized='table') }}

SELECT
    doc_id,
    filename,
    REGEXP_REPLACE(filename, '\\.txt$', '') AS book_title,
    source,
    TRIM(raw_text)                           AS clean_text,
    LENGTH(TRIM(raw_text))                   AS char_count,
    loaded_at
FROM {{ source('raw', 'raw_documents') }}
WHERE raw_text IS NOT NULL
  AND LENGTH(TRIM(raw_text)) > 50