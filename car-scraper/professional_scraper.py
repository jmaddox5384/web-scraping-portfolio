#!/usr/bin/env python3
"""
Professional Web Scraping Framework
Demonstrates enterprise-level scraping patterns
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import logging
from dataclasses import dataclass
from typing import List, Optional
import json

@dataclass
class ScrapingResult:
    title: str
    price: float
    url: str
    source: str
    scraped_at: str

class ProfessionalScraper:
    def __init__(self, delay_range=(1, 3), max_retries=3):
        self.session = requests.Session()
        self.delay_range = delay_range
        self.max_retries = max_retries
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('../logs/scraper.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def get_headers(self):
        return {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
    
    def make_request(self, url: str) -> Optional[requests.Response]:
        """Make HTTP request with retry logic and rate limiting"""
        for attempt in range(self.max_retries):
            try:
                # Random delay for rate limiting
                delay = random.uniform(*self.delay_range)
                time.sleep(delay)
                
                response = self.session.get(url, headers=self.get_headers(), timeout=10)
                response.raise_for_status()
                
                self.logger.info(f"Successfully scraped: {url}")
                return response
                
            except Exception as e:
                self.logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt == self.max_retries - 1:
                    self.logger.error(f"All attempts failed for {url}")
                    return None
                
        return None
    
    def scrape_quotes_demo(self) -> List[ScrapingResult]:
        """Demo scraper using quotes.toscrape.com (scraper-friendly site)"""
        results = []
        base_url = "http://quotes.toscrape.com"
        
        # Scrape multiple pages
        for page in range(1, 4):  # Pages 1-3
            url = f"{base_url}/page/{page}/" if page > 1 else base_url
            response = self.make_request(url)
            
            if not response:
                continue
                
            soup = BeautifulSoup(response.content, 'html.parser')
            quotes = soup.find_all('div', class_='quote')
            
            for quote in quotes:
                try:
                    text = quote.find('span', class_='text').get_text(strip=True)
                    author = quote.find('small', class_='author').get_text(strip=True)
                    
                    # Simulate price extraction (for demo purposes)
                    simulated_price = len(text) * 0.1  # Price based on quote length
                    
                    result = ScrapingResult(
                        title=f"Quote by {author}",
                        price=round(simulated_price, 2),
                        url=url,
                        source="Quotes Demo",
                        scraped_at=pd.Timestamp.now().isoformat()
                    )
                    results.append(result)
                    
                except Exception as e:
                    self.logger.warning(f"Failed to parse quote: {e}")
                    continue
        
        return results
    
    def analyze_results(self, results: List[ScrapingResult]) -> pd.DataFrame:
        """Analyze scraping results and generate insights"""
        if not results:
            return pd.DataFrame()
            
        # Convert to DataFrame
        df = pd.DataFrame([vars(r) for r in results])
        
        # Add analysis columns
        df['price_category'] = pd.cut(df['price'], bins=3, labels=['Low', 'Medium', 'High'])
        df['title_length'] = df['title'].str.len()
        
        # Save detailed results
        df.to_csv('../data/professional_scraping_results.csv', index=False)
        
        # Generate summary statistics
        summary = {
            'total_items': len(df),
            'avg_price': df['price'].mean(),
            'price_range': [df['price'].min(), df['price'].max()],
            'sources': df['source'].unique().tolist(),
            'scraping_duration': (pd.Timestamp.now() - pd.Timestamp(df['scraped_at'].iloc[0])).seconds
        }
        
        with open('../data/scraping_summary.json', 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        return df
    
    def generate_report(self, df: pd.DataFrame):
        """Generate professional scraping report"""
        if df.empty:
            print("No data to report")
            return
            
        print("=== PROFESSIONAL SCRAPING REPORT ===")
        print(f"Total Items Scraped: {len(df)}")
        print(f"Average Price: ${df['price'].mean():.2f}")
        print(f"Price Range: ${df['price'].min():.2f} - ${df['price'].max():.2f}")
        print(f"Sources: {', '.join(df['source'].unique())}")
        
        print("\nTop 5 Results by Price:")
        for i, (_, row) in enumerate(df.nlargest(5, 'price').iterrows(), 1):
            print(f"{i}. {row['title']} - ${row['price']:.2f}")
        
        print("\nPrice Distribution:")
        print(df['price_category'].value_counts())
        
        print(f"\nDetailed results saved to: ../data/professional_scraping_results.csv")

def main():
    scraper = ProfessionalScraper()
    
    print("Starting professional scraping demo...")
    results = scraper.scrape_quotes_demo()
    
    if results:
        df = scraper.analyze_results(results)
        scraper.generate_report(df)
    else:
        print("No results found")

if __name__ == "__main__":
    main()
