"""Check database statistics"""
from models import get_conn

conn = get_conn()

# Teachers count
r = conn.execute('SELECT COUNT(*) as cnt FROM teachers').fetchone()
print(f"Teachers in DB: {r['cnt']}")

# Sample teachers
print("\nSample teachers:")
teachers = conn.execute('SELECT name, rank, research_direction FROM teachers LIMIT 5').fetchall()
for t in teachers:
    print(f"  - {t['name']} | {t['rank']} | {t['research_direction'][:30] if t['research_direction'] else 'N/A'}")

# Kaoyan count
r2 = conn.execute('SELECT COUNT(*) as cnt FROM kaoyan_notices').fetchone()
print(f"\nKaoyan notices in DB: {r2['cnt']}")

# Date range
r3 = conn.execute('SELECT MIN(published_at) as min_date, MAX(published_at) as max_date FROM kaoyan_notices').fetchone()
print(f"Kaoyan date range: {r3['min_date']} to {r3['max_date']}")

# Sample kaoyan
print("\nLatest kaoyan notices:")
notices = conn.execute('SELECT title, published_at FROM kaoyan_notices ORDER BY published_at DESC LIMIT 5').fetchall()
for n in notices:
    print(f"  - {n['published_at']}: {n['title'][:40]}")

# News sample with time
print("\nLatest news with times:")
news = conn.execute('SELECT title, published_at, source FROM news ORDER BY published_at DESC LIMIT 5').fetchall()
for n in news:
    print(f"  - {n['published_at']}: [{n['source']}] {n['title'][:30]}")
