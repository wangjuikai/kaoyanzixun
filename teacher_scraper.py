"""
导师信息爬虫模块
从高校官网抓取导师简介、研究方向、联系方式等
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re
from models import save_teachers, get_conn

# 请求头
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

# 重点关注的研究方向关键词
FOCUS_KEYWORDS = [
    '自动化', '控制', '控制工程', '控制科学', '自动控制',
    '机器人', '智能控制', 'PLC', '运动控制', '伺服',
    'automation', 'control', 'robot', 'servo'
]

# 导师列表页配置
TEACHER_SOURCES = [
    {
        'university': '福州大学',
        'college': '电气工程与自动化学院',
        'list_url': 'https://dqxy.fzu.edu.cn/szdw/jsml.htm',
        'base_url': 'https://dqxy.fzu.edu.cn',
        'encoding': 'utf-8',
    },
]

# 根据URL中的info编号判断职称级别
RANK_MAPPING = {
    '1111': '国家级人才',
    '1010': '正高级',
    '1011': '副高级',
    '1012': '中级职称',
    '1013': '兼职教授',
}


def is_focus_teacher(research_direction):
    """判断是否为重点关注的研究方向"""
    if not research_direction:
        return 0
    text = research_direction.lower()
    for kw in FOCUS_KEYWORDS:
        if kw.lower() in text:
            return 1
    return 0


def normalize_biography(text):
    """清洗并去除重复简介内容"""
    if not text:
        return ''

    cleaned = re.sub(r'\s+', ' ', text).strip()
    if not cleaned:
        return ''

    # 句子级去重，保留原顺序
    parts = re.split(r'(?<=[。！？])\s*', cleaned)
    seen = set()
    unique_parts = []
    for part in parts:
        if not part:
            continue
        if part in seen:
            continue
        seen.add(part)
        unique_parts.append(part)

    deduped = ' '.join(unique_parts).strip()

    # 处理明显的前后重复
    if len(deduped) > 40:
        half = len(deduped) // 2
        if deduped[:half] == deduped[half:]:
            deduped = deduped[:half].strip()

    return deduped


def fetch_teacher_list(source):
    """获取导师列表"""
    print(f"Fetching teacher list from {source['university']} - {source['college']}...")
    
    teachers = []
    try:
        response = requests.get(source['list_url'], headers=HEADERS, timeout=30)
        response.encoding = source['encoding']
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找导师链接 - 格式: ../info/1010/xxxx.htm 或 info/1011/xxxx.htm 或 info/1111/xxxx.htm
        links = soup.find_all('a', href=re.compile(r'(?:\.\./)?info/(10\d+|1111)/\d+\.htm'))
        
        seen_names = set()
        
        for link in links:
            name = link.get_text(strip=True)
            href = link.get('href', '')
            
            # 跳过空名字或重复
            if not name or len(name) > 20 or name in seen_names:
                continue
            seen_names.add(name)
            
            # 尝试从URL中提取职称级别
            rank = ''
            rank_match = re.search(r'info/(10\d+|1111)/', href)
            if rank_match:
                rank_code = rank_match.group(1)
                rank = RANK_MAPPING.get(rank_code, '')
            
            # 构建完整URL
            # 处理 ../info/xxx 格式的相对路径
            if href.startswith('../'):
                href = href[3:]  # 移除 ../ 前缀
            
            if href.startswith('/'):
                full_url = source['base_url'] + href
            elif href.startswith('http'):
                full_url = href
            else:
                full_url = source['base_url'] + '/' + href
            
            teachers.append({
                'name': name,
                'link': full_url,
                'university': source['university'],
                'college': source['college'],
                'rank': rank,
            })
        
        print(f"  Found {len(teachers)} teachers in list")
        return teachers
        
    except Exception as e:
        print(f"Error fetching teacher list: {e}")
        return []


def fetch_teacher_detail(teacher_info):
    """抓取单个导师的详细信息"""
    try:
        response = requests.get(teacher_info['link'], headers=HEADERS, timeout=30)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 获取页面文本
        content = soup.get_text()
        
        # 提取信息
        # 职称
        title_match = re.search(r'职称[：:]\s*([^\n]+)', content)
        title = title_match.group(1).strip() if title_match else ''
        
        # 邮箱
        email_match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', content)
        email = email_match.group(0) if email_match else ''
        
        # 研究方向
        research_match = re.search(r'研究方向[：:]\s*([^\n]+)', content)
        research_direction = research_match.group(1).strip() if research_match else ''
        
        # 个人简介 - 尝试多种模式
        biography = ''
        bio_patterns = [
            r'个人简介[：:\s]*\n([\s\S]*?)(?=研究方向|教育经历|科研项目|教学简介|科研简介|$)',
            r'简\s*介[：:\s]*\n([\s\S]*?)(?=研究方向|教育经历|科研项目|教学简介|科研简介|$)',
            r'科研简介[：:\s]*\n([\s\S]*?)(?=研究方向|教育经历|科研项目|教学简介|近五年|$)',
            r'教学简介[：:\s]*\n([\s\S]*?)(?=研究方向|教育经历|科研项目|科研简介|$)',
            r'基本信息[\s\S]*?简\s*介[：:]?\s*([^\n]+)',
        ]
        for pattern in bio_patterns:
            bio_match = re.search(pattern, content)
            if bio_match:
                biography = bio_match.group(1).strip()[:800]
                break
        
        # 如果没找到简介，尝试从页面开头提取
        if not biography:
            # 获取主要内容区域
            main_content = soup.find('div', class_=re.compile(r'content|article|main', re.I))
            if main_content:
                paragraphs = main_content.find_all('p')
                for p in paragraphs[:3]:
                    text = p.get_text(strip=True)
                    if len(text) > 50 and '邮箱' not in text and '电话' not in text:
                        biography = text[:500]
                        break

        biography = normalize_biography(biography)
        
        # 教育经历
        edu_section = re.search(r'教育经历[^\n]*\n([\s\S]*?)(?=###|科研项目|教学简介|$)', content)
        education = edu_section.group(1).strip()[:500] if edu_section else ''
        
        # 科研项目（取前500字符）
        projects_section = re.search(r'科研项目[^\n]*\n([\s\S]*?)(?=###|代表性论文|$)', content)
        projects = projects_section.group(1).strip()[:500] if projects_section else ''
        
        # 代表论文（取前3篇）
        papers_section = re.search(r'代表性论文[^\n]*\n([\s\S]*?)(?=上一篇|下一篇|福州大学|$)', content)
        papers = papers_section.group(1).strip()[:800] if papers_section else ''
        
        # 判断是否为重点关注
        is_focus = is_focus_teacher(research_direction)
        
        return {
            'name': teacher_info['name'],
            'link': teacher_info['link'],
            'university': teacher_info['university'],
            'college': teacher_info['college'],
            'title': title,
            'rank': teacher_info.get('rank', ''),
            'email': email,
            'research_direction': research_direction,
            'biography': biography,
            'education': education,
            'projects': projects,
            'papers': papers,
            'is_focus': is_focus,
        }
        
    except Exception as e:
        print(f"  Error fetching detail for {teacher_info['name']}: {e}")
        return None


def run_teacher_scraper():
    """主爬虫函数"""
    all_teachers = []
    print(f"=== Starting Teacher Scraper at {datetime.now()} ===")
    
    for source in TEACHER_SOURCES:
        # 获取导师列表
        teacher_list = fetch_teacher_list(source)
        
        # 逐个获取详情
        for i, teacher in enumerate(teacher_list):
            print(f"  [{i+1}/{len(teacher_list)}] Fetching {teacher['name']}...")
            detail = fetch_teacher_detail(teacher)
            if detail:
                all_teachers.append(detail)
    
    print(f"Fetched {len(all_teachers)} teacher profiles total.")
    
    # 保存到数据库
    count = save_teachers(all_teachers)
    print(f"Saved {count} teacher profiles to DB.")
    print("=== Teacher Scraper Finished ===")
    
    return len(all_teachers)


if __name__ == '__main__':
    from models import init_teacher_db
    init_teacher_db()
    run_teacher_scraper()
