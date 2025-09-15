#!/usr/bin/env python3
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import pandas as pd

def scrape_dynamic_content():
    """Scrape sites with JavaScript-loaded content"""
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    driver = webdriver.Chrome(options=options)
    
    try:
        # Example: Scrape dynamic quotes site
        driver.get("http://quotes.toscrape.com/js/")
        
        # Wait for content to load
        wait = WebDriverWait(driver, 10)
        quotes = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "quote")))
        
        data = []
        for quote in quotes:
            text = quote.find_element(By.CLASS_NAME, "text").text
            author = quote.find_element(By.CLASS_NAME, "author").text
            data.append({"text": text, "author": author})
        
        df = pd.DataFrame(data)
        df.to_csv("../data/dynamic_quotes.csv", index=False)
        print(f"Scraped {len(data)} quotes from JavaScript site")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    scrape_dynamic_content()
