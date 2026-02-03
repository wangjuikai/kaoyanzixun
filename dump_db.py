
import sqlite3
import os

DB_PATH = 'news.db'
OUTPUT_FILE = 'db_dump.txt'

def dump_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("=== TEACHERS ===\n")
        rows = conn.execute("SELECT name, biography FROM teachers WHERE biography != '' LIMIT 3").fetchall()
        for row in rows:
            f.write(f"Name: {row['name']}\nBio: {row['biography']}\n\n")
            
        f.write("\n=== KAOYAN ===\n")
        rows = conn.execute("SELECT title, content FROM kaoyan_notices WHERE content != '' LIMIT 3").fetchall()
        for row in rows:
            f.write(f"Title: {row['title']}\nContent: {row['content']}\n\n")

    print(f"Dumped to {OUTPUT_FILE}")

dump_db()
