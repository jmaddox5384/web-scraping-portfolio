#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from fake_useragent import UserAgent
import re

class EnhancedAutoTraderScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        
    def get_rotating_headers(self):
        headers_list = [
            {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Referer': 'https://www.google.com/',
            },
            {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Connection': 'keep-alive',
            }
        ]
        return random.choice(headers_list)
    
    def scrape_multiple_pages(self, zip_code="10001", max_price=30000, pages=3):
        all_cars = []
        
        for page in range(pages):
            print(f"Scraping page {page + 1}...")
            
            # Different URL patterns to try
            urls = [
                f"https://www.autotrader.com/cars-for-sale/all-cars/{zip_code}?dma=&searchRadius=50&priceRange=&location=&marketExtension=include&maxPrice={max_price}&sortBy=price&firstRecord={page * 25}",
                f"https://www.autotrader.com/cars-for-sale/used-cars/{zip_code}?searchRadius=50&maxPrice={max_price}&firstRecord={page * 25}",
            ]
            
            for url in urls:
                cars = self.scrape_single_page(url)
                if cars:
                    all_cars.extend(cars)
                    break
                    
            # Random delay between pages
            time.sleep(random.uniform(3, 6))
            
        return all_cars
    
    def scrape_single_page(self, url):
        headers = self.get_rotating_headers()
        cars = []
        
        try:
            response = self.session.get(url, headers=headers, timeout=15)
            if response.status_code != 200:
                return []
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try multiple selector strategies
            selectors = [
                'div[data-cmp="inventoryListing"]',
                '.inventory-listing',
                '[data-qa="vehicle-card"]',
                '.listing-container',
                '.srp-listing'
            ]
            
            for selector in selectors:
                listings = soup.select(selector)
                if len(listings) > 1:  # Found multiple listings
                    break
            
            print(f"Found {len(listings)} potential listings")
            
            for listing in listings:
                car_data = self.extract_car_data(listing)
                if car_data:
                    cars.append(car_data)
                    
        except Exception as e:
            print(f"Error scraping: {e}")
            
        return cars
    
    def extract_car_data(self, listing):
        try:
            # Multiple title selectors
            title = None
            for selector in ['h3', 'h2', '[data-cmp="subheadText"]', '.heading-3', '.listing-title']:
                elem = listing.select_one(selector)
                if elem and elem.get_text(strip=True):
                    title = elem.get_text(strip=True)
                    break
            
            # Multiple price selectors
            price = None
            for selector in ['[data-cmp="price"]', '.first-price', '.price-section', '.primary-price']:
                elem = listing.select_one(selector)
                if elem:
                    price_text = elem.get_text(strip=True)
                    price = self.extract_price(price_text)
                    if price:
                        break
            
            # Extract mileage
            mileage = "N/A"
            for selector in ['.miles', '[data-cmp="mileage"]', '.vehicle-miles']:
                elem = listing.select_one(selector)
                if elem:
                    mileage = elem.get_text(strip=True)
                    break
            
            if title and price and price > 1000:  # Basic validation
                return {
                    'title': title,
                    'price': price,
                    'mileage': mileage,
                    'source': 'AutoTrader'
                }
                
        except Exception:
            pass
            
        return None
    
    def extract_price(self, price_text):
        if not price_text:
            return None
        clean_price = re.sub(r'[^\d]', '', price_text)
        try:
            return float(clean_price) if clean_price else None
        except:
            return None

def main():
    scraper = EnhancedAutoTraderScraper()
    
    zip_code = input("Enter ZIP code (or Enter for 10001): ").strip() or "10001"
    max_price = int(input("Enter max price (or Enter for 30000): ").strip() or "30000")
    
    cars = scraper.scrape_multiple_pages(zip_code, max_price, pages=2)
    
    if cars:
        df = pd.DataFrame(cars)
        df = df.drop_duplicates(subset=['title', 'price'])
        df = df.sort_values('price')
        
        df.to_csv('../data/enhanced_car_deals.csv', index=False)
        
        print(f"\nFound {len(df)} unique cars!")
        print(f"Price range: ${df['price'].min():,.0f} - ${df['price'].max():,.0f}")
        
        print("\nBest Deals:")
        for i, (_, car) in enumerate(df.head(10).iterrows(), 1):
            print(f"{i}. {car['title']} - ${car['price']:,.0f}")
            
    else:
        print("No cars found")

if __name__ == "__main__":
    main()
