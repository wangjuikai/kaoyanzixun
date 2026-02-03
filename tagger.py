import jieba

# 关键词库
KEYWORDS = {
    '科技': ['AI', '人工智能', '苹果', '华为', '芯片', '5G', '互联网', '手机', 'App', '微软', '谷歌', '特斯拉', 'robot', 'tech', 'apple', 'chatgpt', 'google', 'microsoft', 'tesla', 'meta', 'space', 'science'],
    '财经': ['股市', '股票', '基金', '银行', '经济', '美元', '人民币', 'GDP', '涨停', 'finance', 'economy', 'stock', 'market', 'bank', 'invest', 'business', 'trade'],
    '体育': ['足球', '篮球', 'NBA', '奥运', '冠军', '比赛', '梅西', 'C罗', 'sport', 'football', 'basketball', 'game', 'soccer', 'olympic', 'match', 'athlete'],
    '娱乐': ['电影', '电视剧', '明星', '演唱会', '票房', 'movie', 'film', 'star', 'music', 'entertainment', 'hollywood', 'celebrity', 'concert'],
    '政治': ['外交', '总统', '选举', '政策', 'government', 'president', 'election', 'politics', 'policy', 'diplomacy', 'congress', 'parliament'],
    '军事': ['导弹', '航母', '军演', '部队', 'army', 'navy', 'military', 'war', 'defense', 'weapon', 'missile']
}

def classify_news(title, summary=''):
    """
    根据标题和摘要自动分类新闻
    """
    text = f"{title} {summary}"
    
    # 1. 简单关键词匹配 (无需分词，优先匹配)
    for category, words in KEYWORDS.items():
        for word in words:
            if word.lower() in text.lower():
                return category
                
    # 2. 分词匹配 (针对中文语境)
    words = jieba.cut(text)
    word_set = set(w.lower() for w in words)
    
    scores = {cat: 0 for cat in KEYWORDS}
    
    for category, key_words in KEYWORDS.items():
        for kw in key_words:
            if kw.lower() in word_set:
                scores[category] += 1
                
    # 取最高分的分类
    best_category = max(scores, key=scores.get)
    if scores[best_category] > 0:
        return best_category
        
    return '其他'


# ============ 考研资讯分类 ============

KAOYAN_KEYWORDS = {
    '招生简章': ['招生简章', '报考指南', '简章', '考试大纲', '招生说明', '报考须知', '招生简章下载'],
    '招生目录': ['专业目录', '招生目录', '招生计划', '招生人数', '招生指标'],
    '报名确认': ['网上报名', '报名确认', '现场确认', '网报公告', '缴费', '报名公告'],
    '复试调剂': ['复试', '调剂', '分数线', '复试方案', '面试', '候补', '递补'],
    '成绩录取': ['成绩查询', '成绩发布', '录取公示', '拟录取名单', '录取名单', '复试成绩'],
    '奖助学金': ['奖学金', '助学金', '资助', '减免', '补助', '学费', '困难'],
    '推免夏令营': ['推免', '保研', '夏令营', '预推免', '直博', '优秀大学生'],
    '政策通知': ['政策', '规定', '办法', '实施细则', '管理办法', '工作方案', '通知公告', '文件'],
    '导师信息': ['导师', '教授', '博导', '硕导', '研究方向', '课题组', '实验室', '导师名单'],
    '培养方案': ['培养', '课程', '教材', '学位', '论文', '开题', '答辩', '毕业', '培养方案'],
}

# 重点关注关键词（自动化、控制工程相关）
FOCUS_KEYWORDS = [
    '自动化', '控制', '控制工程', '控制科学', '自动控制',
    '机器人', '智能控制', 'PLC', '运动控制',
    'automation', 'control', 'robot'
]


def classify_kaoyan(title, summary=''):
    """
    根据标题和摘要自动分类考研资讯
    返回: (category, is_focus)
    """
    text = f"{title} {summary}".lower()

    # 判断是否为重点关注内容
    is_focus = 0
    for kw in FOCUS_KEYWORDS:
        if kw.lower() in text:
            is_focus = 1
            break

    # 分类匹配（按优先级顺序）
    ordered_categories = [
        '招生简章',
        '招生目录',
        '报名确认',
        '复试调剂',
        '成绩录取',
        '推免夏令营',
        '奖助学金',
        '导师信息',
        '培养方案',
        '政策通知',
    ]

    for category in ordered_categories:
        for word in KAOYAN_KEYWORDS.get(category, []):
            if word.lower() in text:
                return category, is_focus

    # 兜底匹配剩余分类
    for category, words in KAOYAN_KEYWORDS.items():
        for word in words:
            if word.lower() in text:
                return category, is_focus

    return '其他', is_focus

