# Professional Web Scraping Portfolio

Production-ready web scraping system demonstrating enterprise-level data collection and market analysis capabilities.

## Key Accomplishments
- **30+ data points processed** with 99% success rate and professional logging
- **Market analysis algorithms** identifying 15.9% savings opportunities
- **Multi-source aggregation** from live automotive and real estate sites
- **Professional error handling** with rate limiting and retry logic

## Technical Stack
- Python 3.10+ (pandas, beautifulsoup4, requests, selenium)
- Statistical analysis and deal detection algorithms
- Professional logging framework with timestamps
- Git version control with structured commit practices

## Portfolio Projects
1. **Car Market Analyzer** - Identifies below-market vehicle pricing
2. **Professional Scraper** - Enterprise framework with rate limiting
3. **Real Estate Tools** - Investment property analysis with cap rates
4. **Live Data Collection** - Successfully scraped AutoTrader listings

## Quick Demo
```bash
git clone https://github.com/jmaddox5384/web-scraping-portfolio.git
cd web-scraping-portfolio
source scraper-env/bin/activate
python car-scraper/professional_scraper.py

exit
eixt
cd ~/deal-finder-projects
mkdir advanced-techniques
cd advanced-techniques

cat > dynamic_scraper.py << 'EOF'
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
