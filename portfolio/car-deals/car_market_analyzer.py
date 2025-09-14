#!/usr/bin/env python3
import pandas as pd
import numpy as np

def analyze_car_market():
    print("Car Market Analysis Demo")
    
    # Sample car data
    cars = [
        {'make': 'Honda', 'model': 'Civic', 'year': 2020, 'price': 18500, 'market_value': 20000},
        {'make': 'Toyota', 'model': 'Camry', 'year': 2019, 'price': 19200, 'market_value': 21500},
        {'make': 'Ford', 'model': 'Focus', 'year': 2021, 'price': 16800, 'market_value': 19000},
        {'make': 'Chevrolet', 'model': 'Cruze', 'year': 2018, 'price': 14500, 'market_value': 16800},
        {'make': 'Nissan', 'model': 'Altima', 'year': 2020, 'price': 17900, 'market_value': 19800},
    ]
    
    df = pd.DataFrame(cars)
    
    # Calculate deal scores
    df['savings'] = df['market_value'] - df['price']
    df['deal_score'] = (df['savings'] / df['price'] * 100).round(1)
    
    # Find good deals
    good_deals = df[df['deal_score'] >= 10].sort_values('deal_score', ascending=False)
    
    print(f"Total cars analyzed: {len(df)}")
    print(f"Good deals found: {len(good_deals)}")
    print(f"Average savings: ${df['savings'].mean():,.0f}")
    
    if len(good_deals) > 0:
        print("\nBest Deals:")
        for i, (_, car) in enumerate(good_deals.iterrows(), 1):
            print(f"{i}. {car['year']} {car['make']} {car['model']} - Save ${car['savings']:,} ({car['deal_score']}%)")
    
    # Save results
    df.to_csv('../../data/car_deals_analysis.csv', index=False)
    print("Results saved to: ../../data/car_deals_analysis.csv")

if __name__ == "__main__":
    analyze_car_market()
