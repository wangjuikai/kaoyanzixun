"""
考研资讯爬虫模块
从各高校官网抓取研究生招生相关通知
支持分页抓取，只保留2020年之后的数据
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re
from tagger import classify_kaoyan
from models import save_kaoyan_notices

# 请求头，模拟浏览器
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

# 只抓取2023年及之后的数据
MIN_YEAR = 2023

# 高校源配置
UNIVERSITY_SOURCES = [
    {
        'university': '福州大学',
        'college': '电气工程与自动化学院',
        'list_url': 'https://dqxy.fzu.edu.cn/tzgg.htm',
        'base_url': 'https://dqxy.fzu.edu.cn',
        'encoding': 'utf-8',
        'total_pages': 22,  # 总页数
    },
]


def parse_date(date_str):
    """解析日期字符串，返回 (formatted_date, year)"""
    if not date_str:
        now = datetime.now()
        return now.strftime('%Y-%m-%d %H:%M:%S'), now.year
    
    # 尝试匹配多种格式
    patterns = [
        (r'(\d{4})-(\d{2})-(\d{2})\s+\d{2}:\d{2}:\d{2}', lambda m: (m.group(0), int(m.group(1)))),
        (r'(\d{4})-(\d{2})-(\d{2})', lambda m: (m.group(0), int(m.group(1)))),
        (r'(\d{4})/(\d{2})/(\d{2})', lambda m: (m.group(0).replace('/', '-'), int(m.group(1)))),
    ]
    
    for pattern, extractor in patterns:
        match = re.search(pattern, date_str)
        if match:
            formatted, year = extractor(match)
            return formatted, year
    
    return datetime.now().strftime('%Y-%m-%d'), datetime.now().year


def get_page_url(base_url, page_num, total_pages):
    """
    生成分页URL
    第1页: /tzgg.htm
    第2页: /tzgg/21.htm (total_pages - 1)
    第3页: /tzgg/20.htm (total_pages - 2)
    ...
    """
    if page_num == 1:
        return f"{base_url}/tzgg.htm"
    else:
        page_index = total_pages - page_num + 1
        return f"{base_url}/tzgg/{page_index}.htm"


def fetch_notice_detail(url, encoding='utf-8'):
    """抓取通知详情页内容"""
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        # 自动检测编码
        response.encoding = response.apparent_encoding
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找内容区域
        # 优先查找 id="vsb_content" (常见于该CMS)
        content_div = soup.find('div', id='vsb_content')
        if not content_div:
            content_div = soup.find('div', class_=re.compile(r'v_news_content|content|article', re.I))
        if not content_div:
            content_div = soup.find('div', id=re.compile(r'content|article', re.I))
        
        if content_div:
            # 移除非内容元素 (如上一篇/下一篇)
            for tag in content_div.find_all(['div', 'p'], class_=re.compile(r'next|prev|context|xgxw')):
                tag.decompose()
                
            # 获取文本内容
            content = content_div.get_text(strip=True)
            # 生成摘要（前200字）
            summary = content[:200] + '...' if len(content) > 200 else content
            return content[:2500], summary  # 增加内容长度限制
        
        return '', ''
    except Exception as e:
        print(f"  Error fetching detail {url}: {e}")
        return '', ''


def fetch_page_notices(url, source, fetch_details=True):
    """抓取单个页面的通知列表"""
    notices = []
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.encoding = source['encoding']
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找通知链接
        links = soup.find_all('a', href=re.compile(r'info/\d+/\d+\.htm'))
        
        seen_titles = set()
        stop_fetching = False
        
        for link in links:
            title = link.get_text(strip=True)
            href = link.get('href', '')
            
            if not title or title in seen_titles:
                continue
            seen_titles.add(title)
            
            # 构建完整URL
            if href.startswith('/'):
                full_url = source['base_url'] + href
            elif href.startswith('http'):
                full_url = href
            else:
                full_url = source['base_url'] + '/' + href
            
            # 提取日期
            parent = link.find_parent()
            date_text = ''
            if parent:
                parent_text = parent.get_text()
                date_match = re.search(r'(\d{4}-\d{2}-\d{2})', parent_text)
                if date_match:
                    date_text = date_match.group(1)
            
            # 解析日期并检查年份
            published_at, year = parse_date(date_text)
            
            # 如果年份小于2020，标记停止
            if year < MIN_YEAR:
                stop_fetching = True
                continue
            
            # 分类
            category, is_focus = classify_kaoyan(title)
            
            # 抓取详情页内容
            content, summary = '', ''
            if fetch_details:
                content, summary = fetch_notice_detail(full_url, source['encoding'])
            
            notices.append({
                'title': title,
                'link': full_url,
                'summary': summary,
                'content': content,
                'published_at': published_at,
                'university': source['university'],
                'college': source['college'],
                'category': category,
                'is_focus': is_focus,
            })
        
        return notices, stop_fetching
        
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return [], False


def fetch_all_notices(source):
    """
    抓取所有分页的通知（2020年及之后）
    """
    print(f"Fetching {source['university']} - {source['college']}...")
    
    all_notices = []
    total_pages = source.get('total_pages', 22)
    
    for page in range(1, total_pages + 1):
        url = get_page_url(source['base_url'], page, total_pages)
        print(f"  Page {page}/{total_pages}: {url}")
        
        notices, should_stop = fetch_page_notices(url, source)
        all_notices.extend(notices)
        
        # 如果发现2020年之前的数据，停止抓取后续页面
        if should_stop:
            print(f"  Reached data before {MIN_YEAR}, stopping pagination.")
            break
    
    print(f"  Total fetched: {len(all_notices)} notices (>= {MIN_YEAR})")
    return all_notices


def run_kaoyan_scraper():
    """主爬虫函数"""
    all_notices = []
    print(f"=== Starting Kaoyan Scraper at {datetime.now()} ===")
    print(f"=== Only fetching data from {MIN_YEAR} onwards ===")
    
    for source in UNIVERSITY_SOURCES:
        notices = fetch_all_notices(source)
        all_notices.extend(notices)
    
    print(f"Fetched {len(all_notices)} kaoyan notices total.")
    
    # 保存到数据库
    count = save_kaoyan_notices(all_notices)
    print(f"Saved {count} new kaoyan notices to DB.")
    print("=== Kaoyan Scraper Finished ===")
    
    return len(all_notices)


if __name__ == '__main__':
    # 测试运行
    from models import init_kaoyan_db
    init_kaoyan_db()
    run_kaoyan_scraper()
