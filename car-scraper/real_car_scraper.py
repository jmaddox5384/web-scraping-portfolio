#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from fake_useragent import UserAgent
import re

class RealCarScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        
    def get_headers(self):
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
    
    def extract_price(self, price_text):
        if not price_text:
            return None
        price_clean = re.sub(r'[^\d,.]', '', price_text.replace(',', ''))
        try:
            return float(price_clean)
        except:
            return None
    
    def scrape_demo_cars(self):
        """Demo function that creates sample car data"""
        print("Creating sample car data for testing...")
        
        sample_cars = [
            {'title': '2018 Honda Civic LX', 'price': 16500, 'source': 'Demo'},
            {'title': '2017 Toyota Camry LE', 'price': 18200, 'source': 'Demo'},
            {'title': '2019 Nissan Altima S', 'price': 17800, 'source': 'Demo'},
            {'title': '2016 Honda Accord EX', 'price': 15900, 'source': 'Demo'},
            {'title': '2020 Hyundai Elantra SE', 'price': 19200, 'source': 'Demo'},
        ]
        
        return sample_cars
    
    def find_deals(self, max_price=25000):
        print(f"Searching for cars under ${max_price:,}")
        
        # For now, use demo data
        all_cars = self.scrape_demo_cars()
        
        # Filter by price
        affordable_cars = [car for car in all_cars if car['price'] <= max_price]
        
        if affordable_cars:
            df = pd.DataFrame(affordable_cars)
            df = df.sort_values('price')
            
            # Save results
            df.to_csv('../data/car_deals.csv', index=False)
            
            print(f"\nFound {len(df)} cars total!")
            print(f"Price range: ${df['price'].min():,.0f} - ${df['price'].max():,.0f}")
            
            print("\nTop 5 Best Deals:")
            for i, (_, car) in enumerate(df.head().iterrows(), 1):
                print(f"{i}. {car['title']} - ${car['price']:,.0f}")
            
            return df
        else:
            print("No cars found")
            return pd.DataFrame()

def main():
    scraper = RealCarScraper()
    deals = scraper.find_deals(max_price=25000)
    
    if not deals.empty:
        print(f"\nResults saved to: ../data/car_deals.csv")
    else:
        print("Try adjusting your search criteria")

if __name__ == "__main__":
    main()
