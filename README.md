cat > README.md <<'EOF'
# E-commerce Data Extractor

A Python-based web scraping project that collects structured product data from an e-commerce demo website, cleans and validates the extracted information, and exports the results into CSV and Excel reports.

## Overview

E-commerce Data Extractor is designed to demonstrate a complete data extraction workflow:

1. Discover product categories.
2. Collect product URLs from each category.
3. Extract detailed product information.
4. Collect product variants such as colors, prices, SKUs, and stock levels.
5. Clean and normalize the extracted data.
6. Validate product records.
7. Export structured datasets to CSV and Excel.

## Data Source

The project uses the public demonstration website:

https://testingurl.dev/scraping/ecommerce

The website is intended for scraping practice and testing. The collected records are demonstration data, not live commercial inventory.

## Features

- Multi-category product scraping
- Product detail extraction
- Product image URL collection
- Product variant extraction
- HTTP session management
- Request timeouts and HTTP error handling
- Relative URL resolution
- Data cleaning and normalization
- Duplicate product detection
- Product data validation
- CSV export
- Multi-sheet Excel reporting
- Excel dashboard with charts
- Automated tests with pytest

## Extracted Fields

### Product information

- Product ID
- Product name
- Category
- Price
- Rating
- Stock quantity
- SKU
- Description
- Product URL
- Main image URL

### Product variants

- Color
- Variant price
- Variant SKU
- Variant stock quantity

## Project Structure

```text
EcommerceDataExtractor/
├── src/
│   ├── scrapers/
│   │   └── ecommerce_scraper.py
│   ├── processors/
│   │   ├── data_cleaner.py
│   │   └── data_validator.py
│   └── exporters/
│       └── data_exporter.py
├── tests/
│   ├── test_pipeline.py
│   └── test_scraper.py
├── exports/
│   ├── products.csv
│   └── ecommerce_report.xlsx
├── requirements.txt
├── .gitignore
└── README.md
## Dashboard Preview

![E-commerce Dashboard](assets/dashboard_preview.png)

The dashboard provides an overview of extracted products, category distribution, average prices, and stock levels.
