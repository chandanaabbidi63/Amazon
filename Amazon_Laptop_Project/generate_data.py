#!/usr/bin/env python3
"""
Generate sample laptop data for analysis
"""

import pandas as pd
import numpy as np

def generate_sample_data(n=120):
    """Generate sample laptop data for analysis"""
    np.random.seed(42)
    
    brands = ['Dell', 'HP', 'Lenovo', 'Asus', 'Acer', 'Apple', 'MSI']
    processors = ['Intel Core i3', 'Intel Core i5', 'Intel Core i7', 'AMD Ryzen 3', 'AMD Ryzen 5', 'AMD Ryzen 7']
    rams = ['4GB', '8GB', '16GB', '32GB']
    storages = ['256GB SSD', '512GB SSD', '1TB SSD', '1TB HDD', '256GB eMMC']
    screen_sizes = [13.3, 14.0, 15.6, 17.3]
    colors = ['Silver', 'Space Grey', 'Black', 'White', 'Blue']
    windows_versions = ['Windows 10', 'Windows 11']
    
    data = []
    for i in range(n):
        brand = np.random.choice(brands)
        processor = np.random.choice(processors)
        ram = np.random.choice(rams)
        storage = np.random.choice(storages)
        screen_size = np.random.choice(screen_sizes)
        color = np.random.choice(colors)
        windows_version = np.random.choice(windows_versions)
        
        # Generate price based on specs
        base_price = 30000
        if 'i7' in processor or 'Ryzen 7' in processor:
            base_price += 25000
        elif 'i5' in processor or 'Ryzen 5' in processor:
            base_price += 15000
        elif 'i3' in processor or 'Ryzen 3' in processor:
            base_price += 5000
        
        if ram == '16GB':
            base_price += 5000
        elif ram == '32GB':
            base_price += 10000
        
        if 'SSD' in storage:
            base_price += 8000
        elif 'HDD' in storage:
            base_price += 2000
        
        if screen_size > 15:
            base_price += 5000
        
        price = base_price + np.random.normal(0, 5000)
        price = max(20000, min(150000, int(price)))
        
        # Generate rating
        rating = np.random.beta(3, 1) * 5
        rating = min(5.0, max(3.0, rating))
        
        title = f'{brand} {processor} {ram} {storage} {screen_size} inch {color} Laptop'
        
        data.append({
            'product_title': title,
            'brand': brand,
            'price': price,
            'rating': round(rating, 1),
            'processor': processor,
            'ram': ram,
            'storage': storage,
            'screen_size': screen_size,
            'color': color,
            'windows_version': windows_version
        })
    
    return pd.DataFrame(data)

def clean_data(df):
    """Clean and standardize the data"""
    # Remove duplicates
    initial_count = len(df)
    df = df.drop_duplicates()
    final_count = len(df)
    print(f'Removed {initial_count - final_count} duplicate rows')

    # Clean price column
    df['price'] = pd.to_numeric(df['price'], errors='coerce')

    # Clean rating column
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
    df['rating'] = df['rating'].clip(0, 5)

    # Standardize categorical columns
    def standardize_processor(proc):
        if pd.isna(proc):
            return None
        proc_str = str(proc).lower()
        if 'i3' in proc_str:
            return 'Intel Core i3'
        elif 'i5' in proc_str:
            return 'Intel Core i5'
        elif 'i7' in proc_str:
            return 'Intel Core i7'
        elif 'i9' in proc_str:
            return 'Intel Core i9'
        elif 'ryzen 3' in proc_str:
            return 'AMD Ryzen 3'
        elif 'ryzen 5' in proc_str:
            return 'AMD Ryzen 5'
        elif 'ryzen 7' in proc_str:
            return 'AMD Ryzen 7'
        else:
            return proc

    df['processor'] = df['processor'].apply(standardize_processor)

    def standardize_ram(ram):
        if pd.isna(ram):
            return None
        ram_str = str(ram).lower()
        if '8gb' in ram_str or '8 gb' in ram_str:
            return '8GB'
        elif '16gb' in ram_str or '16 gb' in ram_str:
            return '16GB'
        elif '4gb' in ram_str or '4 gb' in ram_str:
            return '4GB'
        elif '32gb' in ram_str or '32 gb' in ram_str:
            return '32GB'
        else:
            return ram

    df['ram'] = df['ram'].apply(standardize_ram)

    def standardize_storage(storage):
        if pd.isna(storage):
            return None
        storage_str = str(storage).upper()
        if 'SSD' in storage_str:
            return 'SSD'
        elif 'HDD' in storage_str:
            return 'HDD'
        elif 'EMMC' in storage_str:
            return 'eMMC'
        else:
            return storage

    df['storage'] = df['storage'].apply(standardize_storage)

    print('Data cleaning completed!')
    print(f'Final dataset shape: {df.shape}')
    
    return df

def main():
    """Main function to generate and clean data"""
    print('Generating sample laptop data...')
    df_raw = generate_sample_data(120)
    df_raw.to_csv('amazon_laptop_raw.csv', index=False)
    print(f'Raw data generated. Shape: {df_raw.shape}')

    # Clean the data
    df_cleaned = clean_data(df_raw)
    
    # Save cleaned data
    df_cleaned.to_csv('amazon_laptop_cleaned.csv', index=False)
    print('Cleaned data saved to amazon_laptop_cleaned.csv')

    # Show basic info
    print('\n=== CLEANED DATA INFO ===')
    print(df_cleaned.info())
    print('\n=== CLEANED DATA SAMPLE ===')
    print(df_cleaned.head())

if __name__ == "__main__":
    main()