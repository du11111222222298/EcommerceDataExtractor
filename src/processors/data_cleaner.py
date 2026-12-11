
import pandas as pd


class DataCleaner:
    NUMERIC_FIELDS = {
        "product_id": "int",
        "price": "float",
        "rating": "float",
        "stock": "int",
    }

    def clean_text(self, value):
        if value is None:
            return None

        value = str(value).strip()
        return " ".join(value.split()) if value else None

    def clean_number(self, value, field_type):
        if value is None or str(value).strip() == "":
            return None

        try:
            number = float(value)

            if field_type == "int":
                return int(number) if number.is_integer() else None

            return number

        except (ValueError, TypeError):
            return None

    def clean_variant(self, variant):
        return {
            "color": self.clean_text(variant.get("color")),
            "price": self.clean_number(
                variant.get("price"), "float"
            ),
            "sku": self.clean_text(variant.get("sku")),
            "stock": self.clean_number(
                variant.get("stock"), "int"
            ),
        }

    def clean_product(self, product):
        cleaned = {}

        for field, value in product.items():
            if field == "variants":
                cleaned[field] = [
                    self.clean_variant(variant)
                    for variant in (value or [])
                ]

            elif field in self.NUMERIC_FIELDS:
                cleaned[field] = self.clean_number(
                    value, self.NUMERIC_FIELDS[field]
                )

            elif isinstance(value, str):
                cleaned[field] = self.clean_text(value)

            else:
                cleaned[field] = value

        return cleaned

    def clean_products(self, products):
        cleaned_products = [
            self.clean_product(product)
            for product in products
        ]

        if not cleaned_products:
            return []

        dataframe = pd.DataFrame(cleaned_products)

        if "product_id" in dataframe.columns:
            dataframe = dataframe.drop_duplicates(
                subset=["product_id"],
                keep="first"
            )

        return dataframe.to_dict(orient="records")
