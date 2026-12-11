
import pandas as pd
from openpyxl import load_workbook

from src.processors.data_cleaner import DataCleaner
from src.processors.data_validator import DataValidator
from src.exporters.data_exporter import DataExporter


def sample_products():
    return [
        {
            "product_id": "1",
            "name": "Laptop Alpha",
            "category": "Laptops",
            "price": "1200",
            "rating": "4.5",
            "stock": "10",
            "sku": "LAP-001",
            "description": "Professional laptop",
            "url": "https://example.com/product/1",
            "image_url": "https://example.com/image/1.jpg",
            "variants": [
                {
                    "color": "Silver",
                    "price": "1200",
                    "sku": "LAP-001-S",
                    "stock": "5"
                },
                {
                    "color": "Black",
                    "price": "1250",
                    "sku": "LAP-001-B",
                    "stock": "5"
                }
            ]
        },
        {
            "product_id": "2",
            "name": "Phone Beta",
            "category": "Phones",
            "price": "800",
            "rating": "4",
            "stock": "20",
            "sku": "PH-002",
            "description": "Smartphone",
            "url": "https://example.com/product/2",
            "image_url": "https://example.com/image/2.jpg",
            "variants": []
        }
    ]


def test_data_cleaner_converts_numeric_fields():
    cleaner = DataCleaner()

    products = cleaner.clean_products(sample_products())

    assert len(products) == 2
    assert products[0]["product_id"] == 1
    assert products[0]["price"] == 1200.0
    assert products[0]["stock"] == 10
    assert products[0]["rating"] == 4.5


def test_data_cleaner_removes_duplicate_products():
    cleaner = DataCleaner()

    products = sample_products()
    products.append(products[0].copy())

    cleaned = cleaner.clean_products(products)

    assert len(cleaned) == 2


def test_data_validator_accepts_valid_products():
    cleaner = DataCleaner()
    validator = DataValidator()

    cleaned = cleaner.clean_products(sample_products())

    valid, invalid = validator.validate_products(cleaned)

    assert len(valid) == 2
    assert len(invalid) == 0


def test_data_validator_detects_missing_fields():
    validator = DataValidator()

    product = sample_products()[0]
    product["sku"] = None

    errors = validator.validate_product(product)

    assert "Missing required field: sku" in errors


def test_exporter_creates_csv_and_excel(tmp_path):
    cleaner = DataCleaner()
    validator = DataValidator()

    cleaned = cleaner.clean_products(sample_products())
    valid, invalid = validator.validate_products(cleaned)

    assert len(invalid) == 0

    exporter = DataExporter(export_dir=tmp_path)
    files = exporter.export_all(valid)

    assert files["csv"].exists()
    assert files["excel"].exists()

    csv_data = pd.read_csv(files["csv"])

    assert len(csv_data) == 2

    workbook = load_workbook(files["excel"])
    assert workbook.sheetnames == [
        "Dashboard",
        "Products",
        "Variants"
    ]

    dashboard = workbook["Dashboard"]

    assert dashboard["A5"].value == 2
    assert dashboard["C5"].value == 2
    assert dashboard["G5"].value == 30
    assert dashboard["A8"].value == 2
    assert len(dashboard._charts) == 2

    assert workbook["Products"].max_row == 3
    assert workbook["Variants"].max_row == 3

    workbook.close()
