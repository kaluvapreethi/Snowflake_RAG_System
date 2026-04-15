import os

# Create a folder for the summaries
os.makedirs("summaries", exist_ok=True)

with open("booksummaries.txt", "r", encoding="utf-8") as f:
    for line in f:
        parts = line.split("\t")
        if len(parts) > 6:
            book_title = parts[2].replace("/", "-") # Clean filename
            summary = parts[6]
            with open(f"summaries/{book_title}.txt", "w", encoding="utf-8") as out:
                out.write(summary)