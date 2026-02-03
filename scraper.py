import feedparser
import time
import calendar
from datetime import datetime, timezone, timedelta
from tagger import classify_news
from models import save_news

# 北京时区 (UTC+8)
BEIJING_TZ = timezone(timedelta(hours=8))

# 新闻源配置
feeds = [
    # 国内源
    {'url': 'http://www.chinanews.com/rss/scroll-news.xml', 'source': '中国新闻网', 'intl': 0},
    {'url': 'http://news.sina.com.cn/rss/roll/1.xml', 'source': '新浪新闻', 'intl': 0},
    {'url': 'http://www.people.com.cn/rss/politics.xml', 'source': '人民网', 'intl': 0},
    {'url': 'https://www.36kr.com/feed', 'source': '36氪', 'intl': 0},
    
    # 国外源 (可能需要代理，但在服务器上通常没问题)
    {'url': 'http://feeds.bbci.co.uk/news/rss.xml', 'source': 'BBC News', 'intl': 1},
    {'url': 'https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml', 'source': 'NY Times', 'intl': 1},
    {'url': 'https://www.reutersagency.com/feed/?best-topics=political-general&post_type=best', 'source': 'Reuters', 'intl': 1},
    {'url': 'https://feeds.npr.org/1001/rss.xml', 'source': 'NPR', 'intl': 1},
]

def parse_date(struct_time):
    """将RSS时间转换为北京时间（UTC+8）"""
    if not struct_time:
        return datetime.now(BEIJING_TZ).strftime('%Y-%m-%d %H:%M:%S')
    
    # struct_time 转为 UTC 时间戳
    timestamp = calendar.timegm(struct_time)
    # 转为 UTC datetime，再转为北京时间
    utc_dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    beijing_dt = utc_dt.astimezone(BEIJING_TZ)
    return beijing_dt.strftime('%Y-%m-%d %H:%M:%S')

def fetch_rss(feed_config):
    """抓取单个RSS源"""
    print(f"Fetching {feed_config['source']}...")
    try:
        # 增加超时设置
        feed = feedparser.parse(feed_config['url'])
        
        news_items = []
        for entry in feed.entries[:20]: # 每个源只取前20条
            title = entry.get('title', '')
            link = entry.get('link', '')
            summary = entry.get('summary', '') or entry.get('description', '')
            published_parsed = entry.get('published_parsed') or entry.get('updated_parsed')
            published_at = parse_date(published_parsed)
            
            # 简单清洗 HTML 标签 (可选，暂时保留)
            
            # 自动分类
            category = classify_news(title, summary)
            
            news_items.append({
                'title': title,
                'link': link,
                'summary': summary,
                'published_at': published_at,
                'source': feed_config['source'],
                'category': category,
                'is_international': feed_config['intl']
            })
            
        return news_items
    except Exception as e:
        print(f"Error fetching {feed_config['source']}: {e}")
        return []

def run_scraper():
    """主抓取函数"""
    all_news = []
    print(f"=== Starting Scraper Job at {datetime.now()} ===")
    
    for feed in feeds:
        items = fetch_rss(feed)
        all_news.extend(items)
        
    print(f"Fetched {len(all_news)} items total.")
    
    # 保存到数据库
    count = save_news(all_news)
    print(f"Saved {count} new items to DB.")
    print("=== Scraper Finished ===")

if __name__ == '__main__':
    # 测试运行
    # import models
    # models.init_db()
    run_scraper()
