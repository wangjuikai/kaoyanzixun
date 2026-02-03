
import requests
from bs4 import BeautifulSoup
import re

url = 'https://dqxy.fzu.edu.cn/info/1068/6047.htm'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
}

try:
    response = requests.get(url, headers=headers)
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Try current selector
    content_div = soup.find('div', id='vsb_content')
    if not content_div:
         content_div = soup.find('div', class_=re.compile(r'v_news_content|content|article', re.I))
    
    if content_div:
        print(f"Content Div Class: {content_div.get('class')}")
        
        # Check Next/Prev
        next_prev = content_div.find_all(string=re.compile(r'上一篇|下一篇'))
        for np in next_prev:
            parent = np.find_parent()
            print(f"Next/Prev Container: <{parent.name} class='{parent.get('class')}'>")
            
        # Check Images
        imgs = content_div.find_all('img')
        print(f"Found {len(imgs)} images.")
        for img in imgs:
            print(f"Img: {img.get('src')}")
            
        # Check Attachments/Links
        links = content_div.find_all('a')
        print(f"Found {len(links)} links.")
        for a in links:
            if 'href' in a.attrs:
                print(f"Link: {a.get_text()} -> {a['href']}")

except Exception as e:
    print(f"Error: {e}")
