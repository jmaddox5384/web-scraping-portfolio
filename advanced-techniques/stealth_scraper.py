#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import random
import time
from fake_useragent import UserAgent
import json

class StealthScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        self.proxy_list = []  # Would contain real proxies in production
        
    def get_stealth_headers(self):
        """Generate realistic browser headers"""
        headers = {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': random.choice(['en-US,en;q=0.9', 'en-GB,en;q=0.8']),
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        }
        return headers
    
    def smart_delay(self):
        """Human-like random delays"""
        delay = random.uniform(1.5, 4.5)
        time.sleep(delay)
        
    def scrape_with_stealth(self, url):
        """Scrape with anti-detection measures"""
        headers = self.get_stealth_headers()
        
        try:
            response = self.session.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            # Random delay after request
            self.smart_delay()
            
            return response.text
            
        except Exception as e:
            print(f"Stealth scraping failed: {e}")
            return None
    
    def demo_stealth_scraping(self):
        """Demonstrate stealth techniques"""
        urls = [
            "http://quotes.toscrape.com/",
            "http://quotes.toscrape.com/page/2/",
        ]
        
        all_data = []
        
        for url in urls:
            print(f"Stealthily scraping: {url}")
            
            html = self.scrape_with_stealth(url)
            if html:
                soup = BeautifulSoup(html, 'html.parser')
                quotes = soup.find_all('div', class_='quote')
                
                for quote in quotes:
                    text = quote.find('span', class_='text').get_text()
                    author = quote.find('small', class_='author').get_text()
                    all_data.append({'text': text, 'author': author})
        
        print(f"Stealth scraping complete: {len(all_data)} items")
        
        # Save with metadata
        result = {
            'scraping_method': 'stealth',
            'total_items': len(all_data),
            'user_agents_rotated': True,
            'delays_implemented': True,
            'data': all_data
        }
        
        with open("../data/stealth_scraping.json", 'w') as f:
            json.dump(result, f, indent=2)

def main():
    scraper = StealthScraper()
    scraper.demo_stealth_scraping()

if __name__ == "__main__":
    main()
