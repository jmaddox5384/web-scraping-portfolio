#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from fake_useragent import UserAgent
import re

class RealEstateDealscraper:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        
    def extract_price(self, price_text):
        if not price_text:
            return None
        clean_price = re.sub(r'[^\d,.]', '', price_text.replace(',', ''))
        try:
            return float(clean_price) if clean_price else None
        except:
            return None
    
    def create_sample_properties(self, max_price=500000):
        """Create sample property data for testing"""
        print("Generating sample real estate data...")
        
        properties = [
            {'address': '123 Oak Street, Jacksonville, FL', 'price': 285000, 'beds': 3, 'baths': 2, 'sqft': 1450, 'source': 'Demo'},
            {'address': '456 Pine Ave, Tallahassee, FL', 'price': 195000, 'beds': 2, 'baths': 1, 'sqft': 1200, 'source': 'Demo'},
            {'address': '789 Maple Dr, Orlando, FL', 'price': 425000, 'beds': 4, 'baths': 3, 'sqft': 2100, 'source': 'Demo'},
            {'address': '321 Cedar Lane, Tampa, FL', 'price': 315000, 'beds': 3, 'baths': 2, 'sqft': 1650, 'source': 'Demo'},
            {'address': '654 Birch Court, Miami, FL', 'price': 475000, 'beds': 3, 'baths': 2, 'sqft': 1350, 'source': 'Demo'},
        ]
        
        # Filter by price
        affordable = [p for p in properties if p['price'] <= max_price]
        return affordable
    
    def calculate_deal_score(self, properties):
        """Calculate deal scores based on price per sqft"""
        for prop in properties:
            if prop['sqft'] > 0:
                prop['price_per_sqft'] = prop['price'] / prop['sqft']
                
                # Simple deal scoring (lower price per sqft = better deal)
                if prop['price_per_sqft'] < 150:
                    prop['deal_score'] = 'Excellent'
                elif prop['price_per_sqft'] < 200:
                    prop['deal_score'] = 'Good'
                else:
                    prop['deal_score'] = 'Fair'
            else:
                prop['price_per_sqft'] = 0
                prop['deal_score'] = 'Unknown'
        
        return properties
    
    def find_property_deals(self, max_price=500000):
        print(f"Searching for properties under ${max_price:,}")
        
        # Get sample properties
        properties = self.create_sample_properties(max_price)
        
        if properties:
            # Calculate deal scores
            properties = self.calculate_deal_score(properties)
            
            # Create DataFrame
            df = pd.DataFrame(properties)
            df = df.sort_values('price_per_sqft')
            
            # Save results
            df.to_csv('../data/property_deals.csv', index=False)
            
            print(f"\nFound {len(df)} properties!")
            print(f"Price range: ${df['price'].min():,.0f} - ${df['price'].max():,.0f}")
            
            print("\nBest Deals (by price per sqft):")
            for i, (_, prop) in enumerate(df.head().iterrows(), 1):
                print(f"{i}. {prop['address']}")
                print(f"   ${prop['price']:,.0f} | {prop['beds']}bed/{prop['baths']}bath | {prop['sqft']} sqft | ${prop['price_per_sqft']:.0f}/sqft ({prop['deal_score']})")
                print()
            
            return df
        else:
            print("No properties found in price range")
            return pd.DataFrame()

def main():
    scraper = RealEstateDealscraper()
    
    max_price = int(input("Enter max property price (or press Enter for 500000): ").strip() or "500000")
    
    deals = scraper.find_property_deals(max_price)
    
    if not deals.empty:
        print(f"Results saved to: ../data/property_deals.csv")

if __name__ == "__main__":
    main()
