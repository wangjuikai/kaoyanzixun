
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
    content_div = soup.find('div', class_=re.compile(r'v_news_content|content|article', re.I))
    if content_div:
        print(f"Found content div with class: {content_div.get('class')}")
        print(f"Content length: {len(content_div.get_text(strip=True))}")
        print(f"Start of content: {content_div.get_text(strip=True)[:100]}")
    else:
        print("Content div NOT found with current selector.")
        # Print all div classes to guess
        divs = soup.find_all('div', class_=True)
        classes = set()
        for div in divs:
            c = div.get('class')
            if isinstance(c, list):
                classes.update(c)
            else:
                classes.add(c)
        print(f"Available div classes: {classes}")

        # Check for form-based content (common in some university CMS)
        forms = soup.find_all('form')
        for form in forms:
            print(f"Found form: {form.get('name')} {form.get('id')}")

except Exception as e:
    print(f"Error: {e}")
