#!/usr/bin/env python3
"""
Amazon Laptop Data Scraper
Scrapes laptop data from Amazon India and extracts required fields
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import re
import time
import random
from fake_useragent import UserAgent
import warnings
warnings.filterwarnings('ignore')

class AmazonLaptopScraper:
    def __init__(self):
        self.base_url = "https://www.amazon.in"
        self.search_url = "https://www.amazon.in/s?k=laptop&ref=nb_sb_noss"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.ua = UserAgent()
        
    def get_random_headers(self):
        """Generate random headers to avoid detection"""
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-us,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def extract_product_info(self, product_div):
        """Extract all required information from a product div"""
        try:
            # Get product title
            title_element = product_div.find('h2', class_='a-size-mini')
            if not title_element:
                title_element = product_div.find('h2', class_='a-size-medium')
            if not title_element:
                title_element = product_div.find('h2')
            
            title = title_element.get_text(strip=True) if title_element else None
            
            # Extract brand from title
            brand = self.extract_brand(title) if title else None
            
            # Get price
            price = self.extract_price(product_div)
            
            # Get rating
            rating = self.extract_rating(product_div)
            
            # Get processor
            processor = self.extract_processor(title) if title else None
            
            # Get RAM
            ram = self.extract_ram(title) if title else None
            
            # Get storage
            storage = self.extract_storage(title) if title else None
            
            # Get screen size
            screen_size = self.extract_screen_size(title) if title else None
            
            # Get color
            color = self.extract_color(title) if title else None
            
            # Get Windows version
            windows_version = self.extract_windows_version(title) if title else None
            
            return {
                'product_title': title,
                'brand': brand,
                'price': price,
                'rating': rating,
                'processor': processor,
                'ram': ram,
                'storage': storage,
                'screen_size': screen_size,
                'color': color,
                'windows_version': windows_version
            }
            
        except Exception as e:
            print(f"Error extracting product info: {e}")
            return None
    
    def extract_brand(self, title):
        """Extract brand from product title"""
        if not title:
            return None
        
        # Common laptop brands
        brands = ['Dell', 'HP', 'Lenovo', 'Asus', 'Acer', 'Apple', 'MSI', 'Razer', 'Huawei', 
                 'Samsung', 'Toshiba', 'Sony', 'LG', 'Microsoft', 'Google', 'Xiaomi', 'Realme']
        
        title_upper = title.upper()
        for brand in brands:
            if brand.upper() in title_upper:
                return brand
        
        # Try regex for brand extraction
        brand_match = re.match(r'^([A-Za-z]+)', title)
        if brand_match:
            return brand_match.group(1)
        
        return None
    
    def extract_price(self, product_div):
        """Extract price from product div"""
        try:
            # Try different price selectors
            price_selectors = [
                '.a-price-whole',
                '.a-offscreen',
                '.sx-price-whole',
                '[class*="price"]',
                '.a-price .a-offscreen'
            ]
            
            for selector in price_selectors:
                price_element = product_div.select_one(selector)
                if price_element:
                    price_text = price_element.get_text(strip=True)
                    price_match = re.search(r'[\d,]+', price_text.replace(',', ''))
                    if price_match:
                        return int(price_match.group())
            
            # Fallback: search in all text
            product_text = product_div.get_text()
            price_match = re.search(r'₹\s?([\d,]+)', product_text)
            if price_match:
                return int(price_match.group(1).replace(',', ''))
                
        except Exception as e:
            print(f"Error extracting price: {e}")
        
        return None
    
    def extract_rating(self, product_div):
        """Extract rating from product div"""
        try:
            # Try different rating selectors
            rating_selectors = [
                '.a-icon-alt',
                '[class*="rating"]',
                '.a-declarative',
                '.a-icon-star'
            ]
            
            for selector in rating_selectors:
                rating_element = product_div.select_one(selector)
                if rating_element:
                    rating_text = rating_element.get_text(strip=True)
                    rating_match = re.search(r'(\d+(\.\d+)?)\s?out of 5', rating_text)
                    if rating_match:
                        return float(rating_match.group(1))
            
            # Fallback: search in all text
            product_text = product_div.get_text()
            rating_match = re.search(r'(\d+(\.\d+)?)\s?out of 5', product_text)
            if rating_match:
                return float(rating_match.group(1))
                
        except Exception as e:
            print(f"Error extracting rating: {e}")
        
        return None
    
    def extract_processor(self, title):
        """Extract processor from title"""
        if not title:
            return None
        
        # Common processors
        processors = [
            'i3', 'i5', 'i7', 'i9',
            'Ryzen 3', 'Ryzen 5', 'Ryzen 7', 'Ryzen 9',
            'Celeron', 'Pentium', 'Athlon', 'A-Series',
            'Core i3', 'Core i5', 'Core i7', 'Core i9'
        ]
        
        title_upper = title.upper()
        for processor in processors:
            if processor.upper() in title_upper:
                return processor
        
        # Regex patterns for processors
        patterns = [
            r'(i[3579])',
            r'(Ryzen\s?\d)',
            r'(Celeron|Pentium|Athlon|A-Series)',
            r'(Core\s?i[3579])'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def extract_ram(self, title):
        """Extract RAM from title"""
        if not title:
            return None
        
        # Look for RAM patterns
        ram_patterns = [
            r'(\d+)\s?GB\s?(RAM)?',
            r'(\d+)\s?(GB)\s?(DDR\d)?',
            r'(RAM\s?(\d+))',
            r'(\d+)\s?GB\s?(Memory)?'
        ]
        
        for pattern in ram_patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                ram_value = match.group(1)
                return f"{ram_value}GB"
        
        return None
    
    def extract_storage(self, title):
        """Extract storage from title"""
        if not title:
            return None
        
        # Look for storage patterns
        storage_patterns = [
            r'(\d+)\s?(GB|TB)\s?(SSD|HDD|eMMC)?',
            r'(SSD\s?(\d+))',
            r'(HDD\s?(\d+))',
            r'(Storage\s?(\d+))'
        ]
        
        for pattern in storage_patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                size = match.group(1)
                unit = match.group(2) if match.group(2) else 'GB'
                type_ = match.group(3) if match.group(3) else ''
                return f"{size}{unit} {type_}".strip()
        
        return None
    
    def extract_screen_size(self, title):
        """Extract screen size from title"""
        if not title:
            return None
        
        # Look for screen size patterns
        screen_patterns = [
            r'(\d+(\.\d+)?)\s?(Inch|Inches|")',
            r'(\d+)\s?\"',
            r'(\d+)\s?inch',
            r'(\d+)\s?inches'
        ]
        
        for pattern in screen_patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                return f"{match.group(1)} inch"
        
        return None
    
    def extract_color(self, title):
        """Extract color from title"""
        if not title:
            return None
        
        # Common laptop colors
        colors = ['Silver', 'Space Grey', 'Space Gray', 'Black', 'White', 'Blue', 'Red', 
                 'Green', 'Gold', 'Rose Gold', 'Pink', 'Purple', 'Orange', 'Yellow']
        
        title_upper = title.upper()
        for color in colors:
            if color.upper() in title_upper:
                return color
        
        # Look for color patterns
        color_patterns = [
            r'(?:Colour|Color)\s*[:-]?\s*([A-Za-z ]+)',
            r'(Silver|Black|White|Blue|Red|Green|Gold|Pink)',
            r'([A-Za-z]+)\s?(Laptop|Notebook)'
        ]
        
        for pattern in color_patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def extract_windows_version(self, title):
        """Extract Windows version from title"""
        if not title:
            return None
        
        # Look for Windows version patterns
        windows_patterns = [
            r'(?:Windows\s*|Win\s*)(\d+)',
            r'(Windows\s?(\d+))',
            r'(Win\s?(\d+))',
            r'(Windows\s?(10|11|12))'
        ]
        
        for pattern in windows_patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                version = match.group(1)
                return f"Windows {version}"
        
        return None
    
    def scrape_page(self, url):
        """Scrape a single page of search results"""
        try:
            headers = self.get_random_headers()
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find product containers
                product_containers = soup.find_all('div', {'data-component-type': 's-search-result'})
                
                if not product_containers:
                    # Alternative selectors
                    product_containers = soup.find_all('div', class_='s-result-item')
                    if not product_containers:
                        product_containers = soup.find_all('div', class_='sg-col-inner')
                
                products = []
                for container in product_containers:
                    product_info = self.extract_product_info(container)
                    if product_info and product_info['product_title']:
                        products.append(product_info)
                
                return products
            else:
                print(f"Failed to retrieve page: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Error scraping page {url}: {e}")
            return []
    
    def scrape_amazon_laptops(self, num_products=100):
        """Main scraping function"""
        print("Starting Amazon laptop data scraping...")
        
        all_products = []
        page = 1
        
        while len(all_products) < num_products:
            print(f"Scraping page {page}...")
            
            # Construct URL for current page
            if page == 1:
                url = self.search_url
            else:
                url = f"{self.search_url}&page={page}"
            
            products = self.scrape_page(url)
            
            if not products:
                print(f"No products found on page {page}. Stopping.")
                break
            
            all_products.extend(products)
            print(f"Found {len(products)} products on page {page}. Total: {len(all_products)}")
            
            # Add delay to be respectful to the server
            time.sleep(random.uniform(2, 5))
            page += 1
        
        print(f"Scraping completed. Total products found: {len(all_products)}")
        return all_products[:num_products]

def main():
    """Main function to run the scraper"""
    scraper = AmazonLaptopScraper()
    
    # Scrape 100+ laptop products
    products = scraper.scrape_amazon_laptops(num_products=120)
    
    if products:
        # Create DataFrame
        df = pd.DataFrame(products)
        
        # Save raw data
        df.to_csv('amazon_laptop_raw.csv', index=False)
        print("Raw data saved to amazon_laptop_raw.csv")
        
        return df
    else:
        print("No data scraped!")
        return None

if __name__ == "__main__":
    main()