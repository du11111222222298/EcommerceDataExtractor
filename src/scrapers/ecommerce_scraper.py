
import re
import time
import requests

from bs4 import BeautifulSoup
from urllib.parse import urljoin


BASE_URL = "https://testingurl.dev"
STORE_URL = f"{BASE_URL}/scraping/ecommerce"


class EcommerceScraper:

    def __init__(self):
        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 "
                "(compatible; EcommerceDataExtractor/1.0)"
            )
        })

    def get_soup(self, url):
        response = self.session.get(url, timeout=20)
        response.raise_for_status()

        return BeautifulSoup(response.text, "html.parser")

    def get_categories(self):
        soup = self.get_soup(STORE_URL)
        categories = []

        for link in soup.select(
            'a[href*="/scraping/ecommerce/category/"]'
        ):
            name = link.get_text(" ", strip=True)

            name = re.sub(
                r"\s+\d+\s+products?$",
                "",
                name,
                flags=re.IGNORECASE
            )

            categories.append({
                "name": name,
                "url": urljoin(BASE_URL, link["href"])
            })

        return categories

    def get_product_links(self, category_url):
        soup = self.get_soup(category_url)
        products = []

        for card in soup.select("a.card[data-product-id]"):
            image = card.select_one("img")
            name = card.select_one("h3")

            products.append({
                "product_id": card.get("data-product-id"),
                "name": name.get_text(strip=True) if name else None,
                "url": urljoin(BASE_URL, card["href"]),
                "image_url": (
                    urljoin(BASE_URL, image["src"])
                    if image and image.get("src")
                    else None
                )
            })

        return products

    def get_product_details(self, product_url):
        soup = self.get_soup(product_url)

        def get_text(selector):
            element = soup.select_one(selector)
            return (
                element.get_text(" ", strip=True)
                if element else None
            )

        def get_attribute(selector, attribute):
            element = soup.select_one(selector)
            return element.get(attribute) if element else None

        product = {
            "name": get_text('[data-field="name"]'),
            "price": get_attribute(
                '[data-field="price"]', "data-value"
            ),
            "rating": get_attribute(
                '[data-field="rating"]', "data-value"
            ),
            "stock": get_attribute(
                '[data-field="stock"]', "data-value"
            ),
            "sku": get_text("#product-sku-display"),
            "description": get_text(
                '[data-field="description"]'
            ),
            "image_url": None,
            "variants": []
        }

        image = soup.select_one(".product-main-image")

        if image and image.get("src"):
            product["image_url"] = urljoin(
                BASE_URL, image["src"]
            )

        for swatch in soup.select(
            ".variant-swatches .swatch"
        ):
            product["variants"].append({
                "color": swatch.get("data-color"),
                "price": swatch.get("data-price"),
                "sku": swatch.get("data-sku"),
                "stock": swatch.get("data-stock")
            })

        return product

    def get_all_products(self):
        all_products = []
        categories = self.get_categories()

        for category in categories:
            print(f"\nScraping category: {category['name']}")

            products = self.get_product_links(category["url"])

            for item in products:
                details = self.get_product_details(item["url"])

                product = {
                    "product_id": item["product_id"],
                    "category": category["name"],
                    "url": item["url"],
                    **details
                }

                all_products.append(product)

                print(f"Scraped: {product['name']}")

                time.sleep(0.3)

        return all_products

    def close(self):
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
