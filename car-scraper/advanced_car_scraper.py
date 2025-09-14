#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from fake_useragent import UserAgent
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import re

class AdvancedCarScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        
    def get_selenium_driver(self):
        """Set up headless Chrome driver"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument(f"--user-agent={self.ua.random}")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
        
    def extract_price(self, price_text):
        if not price_text:
            return None
        # Remove everything except digits, commas, and decimals
        clean_price = re.sub(r'[^\d,.]', '', price_text.replace(',', ''))
        try:
            return float(clean_price) if clean_price else None
        except:
            return None
    
    def scrape_cars_com_selenium(self, zip_code="10001", max_price=30000):
        """Scrape Cars.com using Selenium for JavaScript content"""
        print("Scraping Cars.com with Selenium...")
        
        driver = self.get_selenium_driver()
        cars = []
        
        try:
            # Build search URL
            search_url = f"https://www.cars.com/shopping/results/?stock_type=used&makes[]=&models[]=&list_price_max={max_price}&maximum_distance=50&zip={zip_code}"
            
            driver.get(search_url)
            time.sleep(3)  # Wait for page to load
            
            # Find car listings
            car_elements = driver.find_elements(By.CSS_SELECTOR, "[data-qa='vehicle-card']")
            
            for element in car_elements[:10]:  # Limit to first 10
                try:
                    # Extract title
                    title_elem = element.find_element(By.CSS_SELECTOR, "h2")
                    title = title_elem.text.strip()
                    
                    # Extract price
                    price_elem = element.find_element(By.CSS_SELECTOR, "[data-qa='price']")
                    price_text = price_elem.text.strip()
                    price = self.extract_price(price_text)
                    
                    # Extract mileage
                    try:
                        mileage_elem = element.find_element(By.CSS_SELECTOR, "[data-qa='miles']")
                        mileage = mileage_elem.text.strip()
                    except:
                        mileage = "N/A"
                    
                    if title and price:
                        cars.append({
                            'title': title,
                            'price': price,
                            'mileage': mileage,
                            'source': 'Cars.com'
                        })
                        
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"Error scraping Cars.com: {e}")
            
        finally:
            driver.quit()
            
        return cars
    
    def scrape_autotrader_requests(self, zip_code="10001", max_price=30000):
        """Scrape AutoTrader using requests (faster)"""
        print("Scraping AutoTrader with requests...")
        
        headers = {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        cars = []
        
        try:
            # AutoTrader search URL
            url = f"https://www.autotrader.com/cars-for-sale/all-cars/{zip_code}?dma=&searchRadius=50&priceRange=&location=&marketExtension=include&maxPrice={max_price}&sortBy=relevance&numRecords=25&firstRecord=0"
            
            response = self.session.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for different possible selectors
            selectors = [
                'div[data-cmp="inventoryListing"]',
                '.inventory-listing',
                '[data-qa="vehicle-card"]'
            ]
            
            listings = []
            for selector in selectors:
                listings = soup.select(selector)
                if listings:
                    break
            
            for listing in listings[:10]:
                try:
                    # Try different title selectors
                    title = None
                    for title_selector in ['h3', 'h2', '[data-cmp="subheadText"]']:
                        title_elem = listing.select_one(title_selector)
                        if title_elem:
                            title = title_elem.get_text(strip=True)
                            break
                    
                    # Try different price selectors
                    price = None
                    for price_selector in ['[data-cmp="price"]', '.first-price', '.price-section']:
                        price_elem = listing.select_one(price_selector)
                        if price_elem:
                            price = self.extract_price(price_elem.get_text(strip=True))
                            break
                    
                    if title and price:
                        cars.append({
                            'title': title,
                            'price': price,
                            'mileage': 'N/A',
                            'source': 'AutoTrader'
                        })
                        
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"Error scraping AutoTrader: {e}")
            
        return cars
    
    def find_car_deals(self, zip_code="10001", max_price=30000):
        """Find car deals from multiple sources"""
        print(f"Searching for cars under ${max_price:,} near {zip_code}")
        
        all_cars = []
        
        # Scrape Cars.com with Selenium
        cars_com_results = self.scrape_cars_com_selenium(zip_code, max_price)
        all_cars.extend(cars_com_results)
        print(f"Found {len(cars_com_results)} cars from Cars.com")
        
        # Wait between requests
        time.sleep(random.uniform(2, 4))
        
        # Scrape AutoTrader with requests
        autotrader_results = self.scrape_autotrader_requests(zip_code, max_price)
        all_cars.extend(autotrader_results)
        print(f"Found {len(autotrader_results)} cars from AutoTrader")
        
        if all_cars:
            # Create DataFrame and analyze
            df = pd.DataFrame(all_cars)
            df = df.dropna(subset=['price'])
            df = df.sort_values('price')
            
            # Save results
            df.to_csv('../data/live_car_deals.csv', index=False)
            
            print(f"\nTotal cars found: {len(df)}")
            if len(df) > 0:
                print(f"Price range: ${df['price'].min():,.0f} - ${df['price'].max():,.0f}")
                
                print("\nTop 5 Best Deals:")
                for i, (_, car) in enumerate(df.head().iterrows(), 1):
                    print(f"{i}. {car['title']} - ${car['price']:,.0f} ({car['source']})")
            
            return df
        else:
            print("No cars found - websites may have changed structure")
            return pd.DataFrame()

def main():
    scraper = AdvancedCarScraper()
    
    # Search for cars (change zip code to your area)
    zip_code = input("Enter your ZIP code (or press Enter for 10001): ").strip() or "10001"
    max_price = int(input("Enter max price (or press Enter for 30000): ").strip() or "30000")
    
    deals = scraper.find_car_deals(zip_code, max_price)
    
    if not deals.empty:
        print(f"\nResults saved to: ../data/live_car_deals.csv")
    else:
        print("No deals found. Try different search criteria.")

if __name__ == "__main__":
    main()
