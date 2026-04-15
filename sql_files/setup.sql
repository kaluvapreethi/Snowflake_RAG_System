-- warehouse, database, schemas
CREATE WAREHOUSE rag_wh WITH WAREHOUSE_SIZE = 'XSMALL' AUTO_SUSPEND = 60;
CREATE DATABASE bookbrain;

USE DATABASE bookbrain;
CREATE SCHEMA raw;
CREATE SCHEMA staging;
CREATE SCHEMA marts;
CREATE SCHEMA vectors;

-- raw landing table
CREATE OR REPLACE TABLE raw.raw_documents (
    doc_id        VARCHAR        DEFAULT UUID_STRING(),
    filename      VARCHAR,
    source        VARCHAR,        -- e.g. 'book_summary'
    raw_text      VARCHAR(16000),
    loaded_at     TIMESTAMP_NTZ  DEFAULT CURRENT_TIMESTAMP()
);

-- internal stage for uploading text files
CREATE OR REPLACE STAGE raw.doc_stage
    FILE_FORMAT = (TYPE = 'CSV' FIELD_OPTIONALLY_ENCLOSED_BY='"' SKIP_HEADER=0);


