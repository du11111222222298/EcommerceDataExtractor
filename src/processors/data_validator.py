
class DataValidator:

    REQUIRED_FIELDS = [
        "product_id",
        "name",
        "category",
        "price",
        "url",
        "sku",
    ]

    def validate_product(self, product):
        errors = []

        for field in self.REQUIRED_FIELDS:
            if product.get(field) is None or product.get(field) == "":
                errors.append(f"Missing required field: {field}")

        if product.get("price") is not None:
            if not isinstance(product["price"], (int, float)):
                errors.append("Price must be numeric")
            elif product["price"] < 0:
                errors.append("Price cannot be negative")

        if product.get("rating") is not None:
            if not isinstance(product["rating"], (int, float)):
                errors.append("Rating must be numeric")
            elif not 0 <= product["rating"] <= 5:
                errors.append("Rating must be between 0 and 5")

        if product.get("stock") is not None:
            if not isinstance(product["stock"], int):
                errors.append("Stock must be an integer")
            elif product["stock"] < 0:
                errors.append("Stock cannot be negative")

        if not isinstance(product.get("variants"), list):
            errors.append("Variants must be a list")

        return errors

    def validate_products(self, products):
        valid_products = []
        invalid_products = []

        seen_ids = set()

        for product in products:
            errors = self.validate_product(product)

            product_id = product.get("product_id")

            if product_id in seen_ids:
                errors.append("Duplicate product ID")

            seen_ids.add(product_id)

            if errors:
                invalid_products.append({
                    "product": product,
                    "errors": errors
                })
            else:
                valid_products.append(product)

        return valid_products, invalid_products
