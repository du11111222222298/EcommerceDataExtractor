
from bs4 import BeautifulSoup

from src.scrapers.ecommerce_scraper import (
    EcommerceScraper,
    BASE_URL,
    STORE_URL
)


def test_get_categories(monkeypatch):
    html = """
    <html>
        <body>
            <a href="/scraping/ecommerce/category/laptops">
                Laptops 15 products
            </a>
            <a href="/scraping/ecommerce/category/phones">
                Phones 15 products
            </a>
        </body>
    </html>
    """

    with EcommerceScraper() as scraper:
        monkeypatch.setattr(
            scraper,
            "get_soup",
            lambda url: BeautifulSoup(html, "html.parser")
        )

        categories = scraper.get_categories()

    assert len(categories) == 2
    assert categories[0]["name"] == "Laptops"
    assert categories[1]["name"] == "Phones"
    assert categories[0]["url"] == (
        f"{BASE_URL}/scraping/ecommerce/category/laptops"
    )


def test_get_product_links(monkeypatch):
    html = """
    <html>
        <body>
            <a class="card"
               data-product-id="1"
               href="/scraping/ecommerce/product/1">

                <h3>Laptop Alpha</h3>

                <img src="/assets/laptop.jpg">
            </a>
        </body>
    </html>
    """

    with EcommerceScraper() as scraper:
        monkeypatch.setattr(
            scraper,
            "get_soup",
            lambda url: BeautifulSoup(html, "html.parser")
        )

        products = scraper.get_product_links(
            f"{BASE_URL}/scraping/ecommerce/category/laptops"
        )

    assert len(products) == 1
    assert products[0]["product_id"] == "1"
    assert products[0]["name"] == "Laptop Alpha"
    assert products[0]["url"] == (
        f"{BASE_URL}/scraping/ecommerce/product/1"
    )
    assert products[0]["image_url"] == (
        f"{BASE_URL}/assets/laptop.jpg"
    )


def test_get_product_details(monkeypatch):
    html = """
    <html>
        <body>
            <h1 data-field="name">Laptop Alpha</h1>

            <span data-field="price" data-value="1200"></span>
            <span data-field="rating" data-value="4.5"></span>
            <span data-field="stock" data-value="10"></span>

            <span id="product-sku-display">LAP-001</span>

            <p data-field="description">
                Professional laptop
            </p>

            <img class="product-main-image"
                 src="/assets/laptop.jpg">

            <div class="variant-swatches">
                <button class="swatch"
                        data-color="Silver"
                        data-price="1200"
                        data-sku="LAP-001-S"
                        data-stock="5">
                </button>

                <button class="swatch"
                        data-color="Black"
                        data-price="1250"
                        data-sku="LAP-001-B"
                        data-stock="5">
                </button>
            </div>
        </body>
    </html>
    """

    with EcommerceScraper() as scraper:
        monkeypatch.setattr(
            scraper,
            "get_soup",
            lambda url: BeautifulSoup(html, "html.parser")
        )

        product = scraper.get_product_details(
            f"{BASE_URL}/scraping/ecommerce/product/1"
        )

    assert product["name"] == "Laptop Alpha"
    assert product["price"] == "1200"
    assert product["rating"] == "4.5"
    assert product["stock"] == "10"
    assert product["sku"] == "LAP-001"
    assert product["description"] == "Professional laptop"
    assert product["image_url"] == (
        f"{BASE_URL}/assets/laptop.jpg"
    )

    assert len(product["variants"]) == 2
    assert product["variants"][0]["color"] == "Silver"
    assert product["variants"][1]["sku"] == "LAP-001-B"
