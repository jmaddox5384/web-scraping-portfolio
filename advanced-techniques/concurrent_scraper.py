#!/usr/bin/env python3
import concurrent.futures
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
from threading import Lock

class ConcurrentScraper:
    def __init__(self, max_workers=3):
        self.max_workers = max_workers
        self.results = []
        self.lock = Lock()
        
    def scrape_single_page(self, page_num):
        """Scrape a single page"""
        url = f"http://quotes.toscrape.com/page/{page_num}/"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            quotes = soup.find_all('div', class_='quote')
            
            page_results = []
            for quote in quotes:
                text = quote.find('span', class_='text').get_text()
                author = quote.find('small', class_='author').get_text()
                page_results.append({
                    'text': text,
                    'author': author,
                    'page': page_num,
                    'scraped_at': time.time()
                })
            
            # Thread-safe result storage
            with self.lock:
                self.results.extend(page_results)
                
            print(f"Page {page_num}: {len(page_results)} quotes")
            return page_results
            
        except Exception as e:
            print(f"Error on page {page_num}: {e}")
            return []
    
    def scrape_multiple_pages(self, pages):
        """Scrape multiple pages concurrently"""
        start_time = time.time()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = [executor.submit(self.scrape_single_page, page) for page in pages]
            
            # Wait for all threads to complete
            concurrent.futures.wait(futures)
        
        end_time = time.time()
        
        print(f"\nConcurrent Scraping Complete:")
        print(f"Total quotes: {len(self.results)}")
        print(f"Pages scraped: {len(pages)}")
        print(f"Total time: {end_time - start_time:.2f} seconds")
        print(f"Average: {len(self.results)/(end_time - start_time):.1f} quotes/second")
        
        # Save results
        df = pd.DataFrame(self.results)
        df.to_csv("../data/concurrent_scraping.csv", index=False)
        
        return df

def main():
    scraper = ConcurrentScraper(max_workers=3)
    pages_to_scrape = list(range(1, 6))  # Pages 1-5
    
    results = scraper.scrape_multiple_pages(pages_to_scrape)

if __name__ == "__main__":
    main()
