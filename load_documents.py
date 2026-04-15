# load_documents.py
import snowflake.connector
import os


conn = snowflake.connector.connect(
    user="uid",
     password="pwd",
    account="acct_name",
     warehouse="rag_wh",
    database="bookbrain", 
    schema="raw"
)
cur = conn.cursor()

DOCS_FOLDER = "./book_summaries"

# for filename in os.listdir(DOCS_FOLDER):
#     if filename.endswith(".txt"):
#         with open(f"{DOCS_FOLDER}/{filename}", "r") as f:
#             text = f.read().replace("'", "\\'")
        
#         cur.execute(f"""
#             INSERT INTO raw.raw_documents (filename, source, raw_text)
#             VALUES ('{filename}', 'book_summary', '{text}')
#         """)
#         print(f"Loaded: {filename}")

# conn.commit()
# cur.close()

for filename in os.listdir(DOCS_FOLDER):
    if filename.endswith(".txt"):
        file_path = os.path.join(DOCS_FOLDER, filename)
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()  # No need to manual replace anymore!
        
        # Use %s as a placeholder; pass the data as a tuple in the second argument
        sql = "INSERT INTO raw.raw_documents (filename, source, raw_text) VALUES (%s, %s, %s)"
        cur.execute(sql, (filename, 'book_summary', text))
        
        print(f"Loaded: {filename}")

conn.commit()
cur.close()