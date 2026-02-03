import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'news.db')

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT UNIQUE NOT NULL,
                link TEXT NOT NULL,
                summary TEXT,
                published_at TEXT,
                source TEXT,
                category TEXT,
                is_international INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        print("Database initialized.")

# Model helper functions
def save_news(news_list):
    count = 0
    with get_conn() as conn:
        for news in news_list:
            try:
                conn.execute('''
                    INSERT OR IGNORE INTO news (title, link, summary, published_at, source, category, is_international)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    news['title'], 
                    news['link'], 
                    news['summary'], 
                    news['published_at'], 
                    news['source'], 
                    news['category'],
                    news['is_international']
                ))
                count += 1 # Note: This counts even if ignored, but simple enough
            except Exception as e:
                print(f"Error saving news: {e}")
        conn.commit()
    return count

def get_latest_news(limit=50, category=None):
    with get_conn() as conn:
        sql = "SELECT * FROM news"
        params = []
        if category:
            sql += " WHERE category = ?"
            params.append(category)
        
        sql += " ORDER BY published_at DESC, created_at DESC LIMIT ?"
        params.append(limit)
        
        rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]

def get_categories():
    with get_conn() as conn:
        rows = conn.execute("SELECT DISTINCT category FROM news WHERE category IS NOT NULL").fetchall()
        return [row['category'] for row in rows]


# ============ 考研资讯相关函数 ============

def init_kaoyan_db():
    """初始化考研资讯表"""
    with get_conn() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS kaoyan_notices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT UNIQUE NOT NULL,
                link TEXT NOT NULL,
                summary TEXT,
                content TEXT,
                published_at TEXT,
                university TEXT,
                college TEXT,
                category TEXT,
                is_focus INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # 添加content字段（如表已存在）
        try:
            conn.execute('ALTER TABLE kaoyan_notices ADD COLUMN content TEXT')
        except:
            pass
        conn.commit()
        print("Kaoyan database initialized.")


def save_kaoyan_notices(notices_list):
    """保存考研通知列表"""
    count = 0
    with get_conn() as conn:
        for notice in notices_list:
            try:
                conn.execute('''
                    INSERT OR IGNORE INTO kaoyan_notices 
                    (title, link, summary, content, published_at, university, college, category, is_focus)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    notice['title'],
                    notice['link'],
                    notice.get('summary', ''),
                    notice.get('content', ''),
                    notice.get('published_at', ''),
                    notice['university'],
                    notice['college'],
                    notice['category'],
                    notice.get('is_focus', 0)
                ))
                count += 1
            except Exception as e:
                print(f"Error saving kaoyan notice: {e}")
        conn.commit()
    return count


def get_latest_kaoyan(limit=None, category=None, university=None, focus_only=False):
    """获取最新考研资讯（limit=None 表示不限制数量）"""
    with get_conn() as conn:
        sql = "SELECT * FROM kaoyan_notices WHERE 1=1"
        params = []
        
        if category and category != '全部':
            sql += " AND category = ?"
            params.append(category)
        
        if university and university != '全部':
            sql += " AND university = ?"
            params.append(university)
        
        if focus_only:
            sql += " AND is_focus = 1"
        
        sql += " ORDER BY published_at DESC, created_at DESC"
        
        # 仅当指定了限制时才添加 LIMIT 子句
        if limit is not None:
            sql += " LIMIT ?"
            params.append(limit)
        
        rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]


def get_kaoyan_categories():
    """获取考研分类列表"""
    with get_conn() as conn:
        rows = conn.execute("SELECT DISTINCT category FROM kaoyan_notices WHERE category IS NOT NULL").fetchall()
        return [row['category'] for row in rows]


def get_universities():
    """获取高校列表"""
    with get_conn() as conn:
        rows = conn.execute("SELECT DISTINCT university FROM kaoyan_notices WHERE university IS NOT NULL").fetchall()
        return [row['university'] for row in rows]


# ============ 导师信息相关函数 ============

def init_teacher_db():
    """初始化导师信息表"""
    with get_conn() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS teachers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                link TEXT UNIQUE NOT NULL,
                university TEXT,
                college TEXT,
                title TEXT,
                rank TEXT,
                email TEXT,
                research_direction TEXT,
                biography TEXT,
                education TEXT,
                projects TEXT,
                papers TEXT,
                is_focus INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # 添加新字段（如表已存在）
        try:
            conn.execute('ALTER TABLE teachers ADD COLUMN rank TEXT')
        except:
            pass
        try:
            conn.execute('ALTER TABLE teachers ADD COLUMN biography TEXT')
        except:
            pass
        conn.commit()
        print("Teacher database initialized.")


def save_teachers(teachers_list):
    """保存导师列表"""
    count = 0
    with get_conn() as conn:
        for teacher in teachers_list:
            try:
                # 使用 INSERT OR REPLACE 来更新已存在的记录
                conn.execute('''
                    INSERT OR REPLACE INTO teachers 
                    (name, link, university, college, title, rank, email, research_direction, 
                     biography, education, projects, papers, is_focus, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    teacher['name'],
                    teacher['link'],
                    teacher['university'],
                    teacher['college'],
                    teacher.get('title', ''),
                    teacher.get('rank', ''),
                    teacher.get('email', ''),
                    teacher.get('research_direction', ''),
                    teacher.get('biography', ''),
                    teacher.get('education', ''),
                    teacher.get('projects', ''),
                    teacher.get('papers', ''),
                    teacher.get('is_focus', 0)
                ))
                count += 1
            except Exception as e:
                print(f"Error saving teacher {teacher.get('name', 'unknown')}: {e}")
        conn.commit()
    return count


def get_teachers(limit=100, focus_only=False, search=None):
    """获取导师列表"""
    with get_conn() as conn:
        sql = "SELECT * FROM teachers WHERE 1=1"
        params = []
        
        if focus_only:
            sql += " AND is_focus = 1"
        
        if search:
            sql += " AND (name LIKE ? OR research_direction LIKE ?)"
            params.extend([f'%{search}%', f'%{search}%'])
        
        sql += " ORDER BY is_focus DESC, name ASC LIMIT ?"
        params.append(limit)
        
        rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]


def get_teacher_by_id(teacher_id):
    """根据ID获取导师详情"""
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM teachers WHERE id = ?", (teacher_id,)).fetchone()
        return dict(row) if row else None

