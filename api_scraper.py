import requests
import pandas as pd

def scrape_crypto_prices():
    """Demonstrate API scraping with real financial data"""
    url = "https://api.coindesk.com/v1/bpi/currentprice.json"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        bitcoin_price = data['bpi']['USD']['rate_float']
        print(f"Live Bitcoin Price: ${bitcoin_price:,.2f}")
        return bitcoin_price
    return None

if __name__ == "__main__":
    scrape_crypto_prices()
