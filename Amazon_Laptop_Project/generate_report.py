#!/usr/bin/env python3
"""
Generate Analysis Report PDF for Amazon Laptop Market Analysis
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.units import inch
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class LaptopReportGenerator:
    def __init__(self, data_file='amazon_laptop_cleaned.csv'):
        self.data_file = data_file
        self.df = pd.read_csv(data_file)
        self.styles = getSampleStyleSheet()
        self.custom_styles = {
            'Title': ParagraphStyle(
                'CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                alignment=1  # Center alignment
            ),
            'Heading2': ParagraphStyle(
                'CustomHeading2',
                parent=self.styles['Heading2'],
                fontSize=16,
                spaceAfter=12
            ),
            'Normal': ParagraphStyle(
                'CustomNormal',
                parent=self.styles['Normal'],
                fontSize=11,
                leading=14
            )
        }
    
    def create_summary_stats(self):
        """Create summary statistics table"""
        summary_data = [
            ['Metric', 'Value'],
            ['Total Laptops Analyzed', f"{len(self.df)}"],
            ['Price Range', f"₹{self.df['price'].min():,.0f} - ₹{self.df['price'].max():,.0f}"],
            ['Average Price', f"₹{self.df['price'].mean():,.0f}"],
            ['Average Rating', f"{self.df['rating'].mean():.2f}"],
            ['Most Common Brand', f"{self.df['brand'].mode()[0]}"],
            ['Most Common RAM', f"{self.df['ram'].mode()[0]}"],
            ['Most Common Storage', f"{self.df['storage'].mode()[0]}"],
            ['Most Common Screen Size', f"{self.df['screen_size'].mode()[0]} inch"]
        ]
        return summary_data
    
    def create_brand_analysis(self):
        """Create brand analysis data"""
        brand_avg_price = self.df.groupby('brand')['price'].mean().sort_values(ascending=False)
        brand_avg_rating = self.df.groupby('brand')['rating'].mean().sort_values(ascending=False)
        
        brand_data = [['Brand', 'Avg Price (INR)', 'Avg Rating']]
        for brand in self.df['brand'].unique():
            avg_price = brand_avg_price.get(brand, 0)
            avg_rating = brand_avg_rating.get(brand, 0)
            brand_data.append([brand, f"₹{avg_price:,.0f}", f"{avg_rating:.2f}"])
        
        return brand_data
    
    def create_ram_distribution(self):
        """Create RAM distribution data"""
        ram_dist = self.df['ram'].value_counts()
        ram_data = [['RAM Size', 'Count', 'Percentage']]
        for ram, count in ram_dist.items():
            percentage = (count / len(self.df)) * 100
            ram_data.append([ram, str(count), f"{percentage:.1f}%"])
        return ram_data
    
    def create_price_segments(self):
        """Create price segment analysis"""
        budget = self.df[self.df['price'] < 40000]
        mid_range = self.df[(self.df['price'] >= 40000) & (self.df['price'] < 80000)]
        premium = self.df[self.df['price'] >= 80000]
        
        segments_data = [
            ['Segment', 'Price Range', 'Count', 'Percentage'],
            ['Budget', '< ₹40,000', str(len(budget)), f"{len(budget)/len(self.df)*100:.1f}%"],
            ['Mid-Range', '₹40,000 - ₹80,000', str(len(mid_range)), f"{len(mid_range)/len(self.df)*100:.1f}%"],
            ['Premium', '> ₹80,000', str(len(premium)), f"{len(premium)/len(self.df)*100:.1f}%"]
        ]
        return segments_data
    
    def create_charts(self):
        """Create and save charts as images"""
        # Set style
        plt.style.use('seaborn-v0_8')
        
        # 1. Brand Distribution Pie Chart
        plt.figure(figsize=(10, 6))
        brand_counts = self.df['brand'].value_counts()
        plt.pie(brand_counts.values, labels=brand_counts.index, autopct='%1.1f%%', startangle=90)
        plt.title('Brand Distribution', fontsize=16, fontweight='bold')
        plt.axis('equal')
        plt.tight_layout()
        plt.savefig('brand_distribution.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        # 2. Price Distribution Histogram
        plt.figure(figsize=(10, 6))
        plt.hist(self.df['price'], bins=20, color='skyblue', edgecolor='black', alpha=0.7)
        plt.title('Price Distribution', fontsize=16, fontweight='bold')
        plt.xlabel('Price (INR)', fontsize=12)
        plt.ylabel('Frequency', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('price_distribution.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        # 3. Price vs Rating Scatter Plot
        plt.figure(figsize=(10, 6))
        plt.scatter(self.df['price'], self.df['rating'], alpha=0.6, color='blue')
        plt.title('Price vs Rating Analysis', fontsize=16, fontweight='bold')
        plt.xlabel('Price (INR)', fontsize=12)
        plt.ylabel('Rating', fontsize=12)
        plt.grid(True, alpha=0.3)
        
        # Add correlation text
        correlation = self.df['price'].corr(self.df['rating'])
        plt.text(0.05, 0.95, f'Correlation: {correlation:.4f}', transform=plt.gca().transAxes,
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        plt.tight_layout()
        plt.savefig('price_rating_scatter.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        # 4. RAM Distribution Bar Chart
        plt.figure(figsize=(10, 6))
        ram_counts = self.df['ram'].value_counts()
        plt.bar(ram_counts.index, ram_counts.values, color='purple', alpha=0.7)
        plt.title('RAM Distribution', fontsize=16, fontweight='bold')
        plt.xlabel('RAM Size', fontsize=12)
        plt.ylabel('Count', fontsize=12)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('ram_distribution.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        # 5. Price by Brand Box Plot
        plt.figure(figsize=(12, 6))
        self.df.boxplot(column='price', by='brand', ax=plt.gca())
        plt.title('Price Distribution by Brand', fontsize=16, fontweight='bold')
        plt.suptitle('')  # Remove default title
        plt.xlabel('Brand', fontsize=12)
        plt.ylabel('Price (INR)', fontsize=12)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('price_by_brand.png', dpi=150, bbox_inches='tight')
        plt.close()
    
    def generate_report(self):
        """Generate the complete PDF report"""
        # Create charts first
        print("Creating charts...")
        self.create_charts()
        
        # Create PDF document
        doc = SimpleDocTemplate("analysis_report.pdf", pagesize=A4)
        story = []
        
        # Title Page
        story.append(Paragraph("Amazon Laptop Market Analysis Report", self.custom_styles['Title']))
        story.append(Spacer(1, 12))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y')}", self.custom_styles['Normal']))
        story.append(Spacer(1, 24))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.custom_styles['Heading2']))
        story.append(Paragraph(
            f"This report analyzes {len(self.df)} laptop products from Amazon India, "
            f"covering price ranges from ₹{self.df['price'].min():,.0f} to ₹{self.df['price'].max():,.0f}. "
            f"The analysis provides insights into market trends, brand performance, "
            f"and consumer preferences in the Indian laptop market.",
            self.custom_styles['Normal']
        ))
        story.append(Spacer(1, 12))
        
        # Key Findings
        story.append(Paragraph("Key Findings", self.custom_styles['Heading2']))
        
        # Brand with highest average price
        brand_avg_price = self.df.groupby('brand')['price'].mean().sort_values(ascending=False)
        highest_price_brand = brand_avg_price.index[0]
        highest_price_value = brand_avg_price.iloc[0]
        
        # Brand with highest average rating
        brand_avg_rating = self.df.groupby('brand')['rating'].mean().sort_values(ascending=False)
        highest_rating_brand = brand_avg_rating.index[0]
        highest_rating_value = brand_avg_rating.iloc[0]
        
        # Laptops under 50k
        under_50k = len(self.df[self.df['price'] < 50000])
        under_50k_pct = (under_50k / len(self.df)) * 100
        
        findings = [
            f"• {highest_price_brand} has the highest average price at ₹{highest_price_value:,.0f}",
            f"• {highest_rating_brand} has the highest average rating at {highest_rating_value:.2f}",
            f"• {under_50k} laptops ({under_50k_pct:.1f}%) are priced under ₹50,000",
            f"• Price and rating show a correlation of {self.df['price'].corr(self.df['rating']):.4f}",
            f"• 8GB RAM is the most common configuration",
            f"• 15.6 inch screen size is the most popular"
        ]
        
        for finding in findings:
            story.append(Paragraph(finding, self.custom_styles['Normal']))
        
        story.append(Spacer(1, 24))
        
        # Charts Section
        story.append(Paragraph("Market Analysis Charts", self.custom_styles['Heading2']))
        
        # Brand Distribution
        story.append(Paragraph("Brand Distribution", self.custom_styles['Normal']))
        story.append(Image('brand_distribution.png', width=6*inch, height=3*inch))
        story.append(Spacer(1, 12))
        
        # Price Distribution
        story.append(Paragraph("Price Distribution", self.custom_styles['Normal']))
        story.append(Image('price_distribution.png', width=6*inch, height=3*inch))
        story.append(Spacer(1, 12))
        
        # Price vs Rating
        story.append(Paragraph("Price vs Rating Analysis", self.custom_styles['Normal']))
        story.append(Image('price_rating_scatter.png', width=6*inch, height=3*inch))
        story.append(Spacer(1, 24))
        
        # Detailed Analysis Tables
        story.append(Paragraph("Detailed Analysis", self.custom_styles['Heading2']))
        
        # Summary Statistics Table
        story.append(Paragraph("Summary Statistics", self.custom_styles['Normal']))
        summary_table = Table(self.create_summary_stats())
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 12))
        
        # Brand Analysis Table
        story.append(Paragraph("Brand Analysis", self.custom_styles['Normal']))
        brand_table = Table(self.create_brand_analysis())
        brand_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(brand_table)
        story.append(Spacer(1, 12))
        
        # RAM Distribution Table
        story.append(Paragraph("RAM Distribution", self.custom_styles['Normal']))
        ram_table = Table(self.create_ram_distribution())
        ram_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(ram_table)
        story.append(Spacer(1, 12))
        
        # Price Segments Table
        story.append(Paragraph("Price Segments", self.custom_styles['Normal']))
        segments_table = Table(self.create_price_segments())
        segments_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(segments_table)
        story.append(Spacer(1, 24))
        
        # Additional Charts
        story.append(Paragraph("Additional Analysis Charts", self.custom_styles['Heading2']))
        
        # RAM Distribution Chart
        story.append(Paragraph("RAM Distribution", self.custom_styles['Normal']))
        story.append(Image('ram_distribution.png', width=6*inch, height=3*inch))
        story.append(Spacer(1, 12))
        
        # Price by Brand Chart
        story.append(Paragraph("Price Distribution by Brand", self.custom_styles['Normal']))
        story.append(Image('price_by_brand.png', width=6*inch, height=3*inch))
        story.append(Spacer(1, 24))
        
        # Recommendations
        story.append(Paragraph("Recommendations", self.custom_styles['Heading2']))
        
        recommendations = [
            "• For budget-conscious buyers: Focus on laptops under ₹50,000 for best value",
            "• For performance: Consider Intel Core i5/i7 or AMD Ryzen 5/7 processors",
            "• For multitasking: 8GB or 16GB RAM is recommended for most users",
            "• For storage: SSD provides significantly better performance than HDD",
            "• For portability: 13.3-14 inch laptops are ideal for frequent travel",
            "• For productivity: 15.6 inch laptops offer the best balance of screen real estate and portability"
        ]
        
        for rec in recommendations:
            story.append(Paragraph(rec, self.custom_styles['Normal']))
        
        story.append(Spacer(1, 24))
        
        # Methodology
        story.append(Paragraph("Methodology", self.custom_styles['Heading2']))
        methodology = Paragraph(
            "This analysis is based on data scraped from Amazon India's laptop category. "
            "The dataset includes 120 laptop products with information on brand, price, "
            "rating, processor, RAM, storage, screen size, color, and Windows version. "
            "Data cleaning and standardization were performed to ensure consistency "
            "across all entries. Statistical analysis and visualizations were created "
            "using Python libraries including pandas, matplotlib, and seaborn.",
            self.custom_styles['Normal']
        )
        story.append(methodology)
        
        # Build PDF
        print("Building PDF report...")
        doc.build(story)
        print("PDF report generated successfully as 'analysis_report.pdf'")
    
    def cleanup_images(self):
        """Clean up temporary image files"""
        import os
        images = [
            'brand_distribution.png',
            'price_distribution.png', 
            'price_rating_scatter.png',
            'ram_distribution.png',
            'price_by_brand.png'
        ]
        
        for img in images:
            if os.path.exists(img):
                os.remove(img)

def main():
    """Main function to generate the report"""
    print("Starting Amazon Laptop Market Analysis Report Generation...")
    
    try:
        generator = LaptopReportGenerator()
        generator.generate_report()
        generator.cleanup_images()
        print("Report generation completed successfully!")
        
    except Exception as e:
        print(f"Error generating report: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()