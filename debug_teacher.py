"""
Debug script to test the teacher scraper
"""
import requests
from bs4 import BeautifulSoup
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

# Teacher list page URL
list_url = 'https://dqxy.fzu.edu.cn/szdw/jsml.htm'

try:
    print(f"Fetching: {list_url}")
    response = requests.get(list_url, headers=HEADERS, timeout=30)
    response.encoding = 'utf-8'
    
    print(f"Status code: {response.status_code}")
    print(f"Content length: {len(response.text)}")
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Try the pattern from teacher_scraper.py
    pattern = re.compile(r'info/(10\d+|1111)/\d+\.htm')
    links = soup.find_all('a', href=pattern)
    print(f"\nLinks matching pattern 'info/(10xx|1111)/xxx.htm': {len(links)}")
    for link in links[:5]:
        print(f"  - {link.get_text(strip=True)}: {link.get('href')}")
    
    # Check all links to understand the actual structure
    print("\n--- All links containing 'info' ---")
    all_info_links = soup.find_all('a', href=re.compile(r'info'))
    print(f"Total 'info' links: {len(all_info_links)}")
    for link in all_info_links[:10]:
        print(f"  - {link.get_text(strip=True)[:30]}: {link.get('href')}")
    
    # Check if page has different link structure
    print("\n--- Sample of all <a> tags with href ---")
    all_links = soup.find_all('a', href=True)
    print(f"Total links: {len(all_links)}")
    for link in all_links[10:20]:  # Skip navigation links at top
        href = link.get('href', '')
        text = link.get_text(strip=True)
        if text and len(text) > 2:
            print(f"  - {text[:30]}: {href}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
