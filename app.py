from flask import Flask, render_template, request, jsonify
import schedule
import time
import threading
from models import (
    init_db, get_latest_news, get_categories,
    init_kaoyan_db, get_latest_kaoyan, get_kaoyan_categories, get_universities,
    init_teacher_db, get_teachers, get_teacher_by_id
)
from scraper import run_scraper
from kaoyan_scraper import run_kaoyan_scraper
from teacher_scraper import run_teacher_scraper

app = Flask(__name__)

# --- 后台定时抓取任务 ---
def schedule_job():
    # 立即运行一次
    print("Running initial scrape...")
    run_scraper()
    run_kaoyan_scraper()
    run_teacher_scraper()
    
    # 新闻：每4小时抓取一次
    schedule.every(4).hours.do(run_scraper)
    
    # 考研资讯：每2小时抓取一次
    schedule.every(2).hours.do(run_kaoyan_scraper)
    
    # 导师信息：每天抓取一次（变化不频繁）
    schedule.every().day.at("03:00").do(run_teacher_scraper)
    
    while True:
        schedule.run_pending()
        time.sleep(60)

# 启动后台线程
def start_scheduler():
    t = threading.Thread(target=schedule_job, daemon=True)
    t.start()

# --- 新闻路由 ---

@app.route('/')
def index():
    categories = get_categories()
    categories.insert(0, '全部')
    news_list = get_latest_news()
    return render_template('index.html', categories=categories, news_list=news_list, active_page='news')

@app.route('/api/news')
def api_news():
    category = request.args.get('category')
    if category == '全部':
        category = None
    news_list = get_latest_news(category=category)
    return jsonify(news_list)

@app.route('/api/refresh', methods=['POST'])
def api_refresh():
    try:
        run_scraper()
        return jsonify({'message': '刷新成功', 'status': 'success'})
    except Exception as e:
        return jsonify({'message': str(e), 'status': 'error'}), 500

# --- 考研资讯路由 ---

@app.route('/kaoyan')
def kaoyan():
    categories = get_kaoyan_categories()
    categories.insert(0, '全部')
    universities = get_universities()
    universities.insert(0, '全部')
    focus_only = request.args.get('focus') == '1'
    kaoyan_list = get_latest_kaoyan(limit=None, focus_only=focus_only)
    return render_template('kaoyan.html', 
                           categories=categories, 
                           universities=universities,
                           kaoyan_list=kaoyan_list,
                           focus_only=focus_only,
                           active_page='kaoyan')

@app.route('/api/kaoyan')
def api_kaoyan():
    category = request.args.get('category')
    university = request.args.get('university')
    focus_only = request.args.get('focus') == '1'
    limit_param = request.args.get('limit')
    limit = None
    if limit_param and limit_param != 'all':
        try:
            limit = int(limit_param)
        except ValueError:
            limit = None
    if category == '全部':
        category = None
    if university == '全部':
        university = None
    kaoyan_list = get_latest_kaoyan(
        limit=limit,
        category=category,
        university=university,
        focus_only=focus_only,
    )
    return jsonify(kaoyan_list)

@app.route('/api/kaoyan/refresh', methods=['POST'])
def api_kaoyan_refresh():
    try:
        run_kaoyan_scraper()
        return jsonify({'message': '考研资讯刷新成功', 'status': 'success'})
    except Exception as e:
        return jsonify({'message': str(e), 'status': 'error'}), 500

# --- 导师信息路由 ---

@app.route('/teachers')
def teachers():
    focus_only = request.args.get('focus') == '1'
    search = request.args.get('search', '')
    teachers_list = get_teachers(focus_only=focus_only, search=search if search else None)
    return render_template('teachers.html',
                           teachers_list=teachers_list,
                           focus_only=focus_only,
                           search=search,
                           active_page='teachers')

@app.route('/teacher/<int:teacher_id>')
def teacher_detail(teacher_id):
    teacher = get_teacher_by_id(teacher_id)
    if not teacher:
        return "导师不存在", 404
    return render_template('teacher_detail.html', teacher=teacher, active_page='teachers')

@app.route('/api/teachers')
def api_teachers():
    focus_only = request.args.get('focus') == '1'
    search = request.args.get('search')
    teachers_list = get_teachers(focus_only=focus_only, search=search if search else None)
    return jsonify(teachers_list)

@app.route('/api/teachers/refresh', methods=['POST'])
def api_teachers_refresh():
    try:
        run_teacher_scraper()
        return jsonify({'message': '导师信息刷新成功', 'status': 'success'})
    except Exception as e:
        return jsonify({'message': str(e), 'status': 'error'}), 500

if __name__ == '__main__':
    # 初始化数据库
    init_db()
    init_kaoyan_db()
    init_teacher_db()
    
    # 启动定时爬虫
    if hasattr(app, 'run'):
        start_scheduler()
    
    app.run(debug=True, port=5001, use_reloader=False)
