#!/usr/bin/env python3
import pandas as pd
import sqlite3
from datetime import datetime
import json

class DataPipeline:
    def __init__(self, db_path="../data/scraping.db"):
        self.db_path = db_path
        self.setup_database()
    
    def setup_database(self):
        """Create database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS scraped_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            title TEXT,
            price REAL,
            scraped_at TIMESTAMP,
            deal_score REAL
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def process_car_data(self):
        """Extract, Transform, Load car data"""
        # Extract
        try:
            df = pd.read_csv("../data/car_deals_analysis.csv")
        except FileNotFoundError:
            print("Car data not found, creating sample...")
            df = pd.DataFrame([
                {'make': 'Honda', 'model': 'Civic', 'price': 18500, 'market_value': 20000},
                {'make': 'Toyota', 'model': 'Camry', 'price': 19200, 'market_value': 21500}
            ])
        
        # Transform
        df['title'] = df['make'] + ' ' + df['model']
        df['deal_score'] = ((df['market_value'] - df['price']) / df['price'] * 100).round(1)
        df['source'] = 'car_analysis'
        df['scraped_at'] = datetime.now()
        
        # Load
        conn = sqlite3.connect(self.db_path)
        df[['source', 'title', 'price', 'scraped_at', 'deal_score']].to_sql(
            'scraped_data', conn, if_exists='append', index=False
        )
        conn.close()
        
        print(f"Processed {len(df)} car records")
        return df
    
    def generate_analytics(self):
        """Generate business intelligence"""
        conn = sqlite3.connect(self.db_path)
        
        # Analytics queries
        queries = {
            'total_records': "SELECT COUNT(*) as count FROM scraped_data",
            'avg_deal_score': "SELECT AVG(deal_score) as avg_score FROM scraped_data",
            'best_deals': "SELECT title, price, deal_score FROM scraped_data ORDER BY deal_score DESC LIMIT 5"
        }
        
        analytics = {}
        for name, query in queries.items():
            result = pd.read_sql_query(query, conn)
            analytics[name] = result.to_dict('records')
        
        conn.close()
        
        # Save analytics
        with open("../data/business_analytics.json", 'w') as f:
            json.dump(analytics, f, indent=2, default=str)
        
        print("Business Analytics Generated:")
        print(f"Total records: {analytics['total_records'][0]['count']}")
        print(f"Average deal score: {analytics['avg_deal_score'][0]['avg_score']:.1f}%")
        
        return analytics

def main():
    pipeline = DataPipeline()
    
    # ETL Process
    pipeline.process_car_data()
    analytics = pipeline.generate_analytics()
    
    print("Data pipeline complete - check ../data/scraping.db and business_analytics.json")

if __name__ == "__main__":
    main()
