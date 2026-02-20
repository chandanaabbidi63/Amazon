#!/usr/bin/env python3
"""
Data Cleaning and Analysis Script for Amazon Laptop Data
"""

import pandas as pd
import numpy as np
import re
from datetime import datetime

class LaptopDataProcessor:
    def __init__(self):
        self.df = None
        
    def load_data(self, file_path):
        """Load the raw data from CSV"""
        try:
            self.df = pd.read_csv(file_path)
            print(f"Data loaded successfully. Shape: {self.df.shape}")
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def check_data_info(self):
        """Check basic data information"""
        print("\n=== DATA INFO ===")
        print(f"Shape: {self.df.shape}")
        print(f"\nColumns: {list(self.df.columns)}")
        print(f"\nData types:\n{self.df.dtypes}")
        print(f"\nMissing values:\n{self.df.isnull().sum()}")
        print(f"\nMissing values percentage:\n{(self.df.isnull().sum() / len(self.df)) * 100}")
        
    def remove_duplicates(self):
        """Remove duplicate rows"""
        initial_count = len(self.df)
        self.df = self.df.drop_duplicates()
        final_count = len(self.df)
        print(f"\nRemoved {initial_count - final_count} duplicate rows")
        
    def clean_price(self):
        """Clean and convert price column to numeric"""
        if 'price' in self.df.columns:
            # Remove non-numeric characters and convert to float
            self.df['price'] = self.df['price'].astype(str).str.replace('[^0-9.]', '', regex=True)
            self.df['price'] = pd.to_numeric(self.df['price'], errors='coerce')
            print("Price column cleaned and converted to numeric")
        
    def clean_rating(self):
        """Clean rating column"""
        if 'rating' in self.df.columns:
            # Convert to numeric
            self.df['rating'] = pd.to_numeric(self.df['rating'], errors='coerce')
            # Ensure ratings are between 0 and 5
            self.df['rating'] = self.df['rating'].clip(0, 5)
            print("Rating column cleaned")
    
    def extract_brand_from_title(self):
        """Extract brand from title if brand column is missing"""
        if 'brand' in self.df.columns and self.df['brand'].isnull().sum() > 0:
            # Common laptop brands
            brands = ['Dell', 'HP', 'Lenovo', 'Asus', 'Acer', 'Apple', 'MSI', 'Razer', 'Huawei', 
                     'Samsung', 'Toshiba', 'Sony', 'LG', 'Microsoft', 'Google', 'Xiaomi', 'Realme']
            
            def extract_brand(title):
                if pd.isna(title):
                    return None
                title_upper = str(title).upper()
                for brand in brands:
                    if brand.upper() in title_upper:
                        return brand
                return None
            
            # Fill missing brands
            missing_brands = self.df['brand'].isnull()
            self.df.loc[missing_brands, 'brand'] = self.df.loc[missing_brands, 'product_title'].apply(extract_brand)
            print("Brand extracted from titles where missing")
    
    def clean_processor(self):
        """Clean processor column"""
        if 'processor' in self.df.columns:
            # Standardize processor names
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
                elif 'ryzen 9' in proc_str:
                    return 'AMD Ryzen 9'
                elif 'celeron' in proc_str:
                    return 'Intel Celeron'
                elif 'pentium' in proc_str:
                    return 'Intel Pentium'
                else:
                    return proc
            
            self.df['processor'] = self.df['processor'].apply(standardize_processor)
            print("Processor column standardized")
    
    def clean_ram(self):
        """Clean RAM column"""
        if 'ram' in self.df.columns:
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
                elif '64gb' in ram_str or '64 gb' in ram_str:
                    return '64GB'
                else:
                    return ram
            
            self.df['ram'] = self.df['ram'].apply(standardize_ram)
            print("RAM column standardized")
    
    def clean_storage(self):
        """Clean storage column"""
        if 'storage' in self.df.columns:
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
            
            self.df['storage'] = self.df['storage'].apply(standardize_storage)
            print("Storage column standardized")
    
    def clean_screen_size(self):
        """Clean screen size column"""
        if 'screen_size' in self.df.columns:
            def extract_screen_size(size):
                if pd.isna(size):
                    return None
                size_str = str(size)
                match = re.search(r'(\d+(\.\d+)?)', size_str)
                if match:
                    return float(match.group(1))
                return None
            
            self.df['screen_size'] = self.df['screen_size'].apply(extract_screen_size)
            print("Screen size column cleaned")
    
    def clean_windows_version(self):
        """Clean Windows version column"""
        if 'windows_version' in self.df.columns:
            def standardize_windows(win):
                if pd.isna(win):
                    return None
                win_str = str(win).lower()
                if 'windows 10' in win_str or 'win10' in win_str:
                    return 'Windows 10'
                elif 'windows 11' in win_str or 'win11' in win_str:
                    return 'Windows 11'
                elif 'windows 12' in win_str or 'win12' in win_str:
                    return 'Windows 12'
                else:
                    return win
            
            self.df['windows_version'] = self.df['windows_version'].apply(standardize_windows)
            print("Windows version column standardized")
    
    def clean_color(self):
        """Clean color column"""
        if 'color' in self.df.columns:
            def standardize_color(color):
                if pd.isna(color):
                    return None
                color_str = str(color).lower().strip()
                if 'silver' in color_str:
                    return 'Silver'
                elif 'space grey' in color_str or 'space gray' in color_str:
                    return 'Space Grey'
                elif 'black' in color_str:
                    return 'Black'
                elif 'white' in color_str:
                    return 'White'
                elif 'blue' in color_str:
                    return 'Blue'
                elif 'red' in color_str:
                    return 'Red'
                elif 'gold' in color_str:
                    return 'Gold'
                else:
                    return color
            
            self.df['color'] = self.df['color'].apply(standardize_color)
            print("Color column standardized")
    
    def clean_data(self):
        """Apply all cleaning functions"""
        print("\n=== CLEANING DATA ===")
        
        # Basic cleaning
        self.remove_duplicates()
        self.clean_price()
        self.clean_rating()
        
        # Extract brand if missing
        self.extract_brand_from_title()
        
        # Clean categorical columns
        self.clean_processor()
        self.clean_ram()
        self.clean_storage()
        self.clean_screen_size()
        self.clean_windows_version()
        self.clean_color()
        
        print("\nData cleaning completed!")
    
    def save_cleaned_data(self, file_path):
        """Save cleaned data to CSV"""
        self.df.to_csv(file_path, index=False)
        print(f"Cleaned data saved to {file_path}")
    
    def get_analysis_results(self):
        """Perform the required analysis and return results"""
        results = {}
        
        print("\n=== ANALYSIS RESULTS ===")
        
        # 1. Which brand has highest average price?
        if 'brand' in self.df.columns and 'price' in self.df.columns:
            brand_avg_price = self.df.groupby('brand')['price'].mean().sort_values(ascending=False)
            results['highest_avg_price_brand'] = brand_avg_price.head(1)
            print(f"1. Brand with highest average price: {brand_avg_price.index[0]} - ₹{brand_avg_price.iloc[0]:,.2f}")
        
        # 2. Which brand has highest average rating?
        if 'brand' in self.df.columns and 'rating' in self.df.columns:
            brand_avg_rating = self.df.groupby('brand')['rating'].mean().sort_values(ascending=False)
            results['highest_avg_rating_brand'] = brand_avg_rating.head(1)
            print(f"2. Brand with highest average rating: {brand_avg_rating.index[0]} - {brand_avg_rating.iloc[0]:.2f}")
        
        # 3. Top 5 most reviewed laptops?
        # Note: We don't have review count, so we'll use price as a proxy or just show top 5 by some metric
        if 'product_title' in self.df.columns:
            # For now, let's show top 5 by price as most expensive might have more reviews
            top_5_expensive = self.df.nlargest(5, 'price')[['product_title', 'price', 'rating']]
            results['top_5_expensive'] = top_5_expensive
            print(f"3. Top 5 most expensive laptops:")
            for i, row in top_5_expensive.iterrows():
                print(f"   {row['product_title'][:50]}... - ₹{row['price']:,.2f} - {row['rating']}")
        
        # 4. What is the average discount percentage?
        # Note: We don't have discount data, so we'll skip this or estimate
        results['avg_discount'] = "Data not available (no discount information in scraped data)"
        print("4. Average discount percentage: Data not available")
        
        # 5. Price vs Rating correlation value?
        if 'price' in self.df.columns and 'rating' in self.df.columns:
            correlation = self.df['price'].corr(self.df['rating'])
            results['price_rating_correlation'] = correlation
            print(f"5. Price vs Rating correlation: {correlation:.4f}")
        
        # 6. Distribution of laptops by RAM
        if 'ram' in self.df.columns:
            ram_distribution = self.df['ram'].value_counts()
            results['ram_distribution'] = ram_distribution
            print(f"6. Distribution of laptops by RAM:")
            for ram, count in ram_distribution.items():
                print(f"   {ram}: {count} laptops")
        
        # 7. Which screen size is most common?
        if 'screen_size' in self.df.columns:
            screen_size_distribution = self.df['screen_size'].value_counts().head(5)
            results['most_common_screen_size'] = screen_size_distribution
            print(f"7. Most common screen sizes:")
            for size, count in screen_size_distribution.items():
                print(f"   {size} inch: {count} laptops")
        
        # 8. How many laptops under ₹50,000?
        if 'price' in self.df.columns:
            under_50k = self.df[self.df['price'] < 50000]
            count_under_50k = len(under_50k)
            results['laptops_under_50k'] = count_under_50k
            print(f"8. Number of laptops under ₹50,000: {count_under_50k}")
        
        return results

def main():
    """Main function to process the data"""
    processor = LaptopDataProcessor()
    
    # Load raw data
    if processor.load_data('amazon_laptop_raw.csv'):
        # Check data info
        processor.check_data_info()
        
        # Clean data
        processor.clean_data()
        
        # Save cleaned data
        processor.save_cleaned_data('amazon_laptop_cleaned.csv')
        
        # Perform analysis
        results = processor.get_analysis_results()
        
        return processor.df, results
    else:
        return None, None

if __name__ == "__main__":
    df, results = main()