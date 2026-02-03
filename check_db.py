
import sqlite3
import os

DB_PATH = 'news.db'

def check_db():
    if not os.path.exists(DB_PATH):
        print("Database not found.")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    print("=== Checking Teacher Data ===")
    try:
        teachers = conn.execute("SELECT name, biography, rank FROM teachers where biography != '' LIMIT 5").fetchall()
        print(f"Found {len(teachers)} teachers with biography populated.")
        for t in teachers:
            print(f"- {t['name']}: {t['rank']} | Bio len: {len(t['biography'])}")
            
        empty_bio = conn.execute("SELECT count(*) FROM teachers WHERE biography = ''").fetchone()[0]
        print(f"Teachers with empty biography: {empty_bio}")
    except Exception as e:
        print(f"Error checking teachers: {e}")

    print("\n=== Checking Kaoyan Data ===")
    try:
        notices = conn.execute("SELECT title, content FROM kaoyan_notices WHERE content != '' LIMIT 5").fetchall()
        print(f"Found {len(notices)} kaoyan notices with content populated.")
        for n in notices:
            print(f"- {n['title'][:20]}: Content len: {len(n['content'])}")
            
        empty_content = conn.execute("SELECT count(*) FROM kaoyan_notices WHERE content = ''").fetchone()[0]
        print(f"Notices with empty content: {empty_content}")
    except Exception as e:
        print(f"Error checking kaoyan: {e}")

check_db()
