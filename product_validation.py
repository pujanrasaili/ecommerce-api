import math


PRODUCT_FIELDS = {
    "name", "description", "price", "stock", "category"
}


def validate_product(data, partial=False):
    if not isinstance(data, dict) or not data:
        return "A non-empty JSON object is required"

    if set(data) - PRODUCT_FIELDS:
        return "Unsupported product fields"

    if not partial and not {"name", "price"}.issubset(data):
        return "Name and price are required"

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 100:
            return "Invalid product name"
        data["name"] = name.strip()

    if "price" in data:
        price = data["price"]
        if type(price) not in (int, float):
            return "Price must be numeric"
        if not 0 < price <= 1000000000 or not math.isfinite(price):
            return "Invalid product price"

    if "stock" in data:
        stock = data["stock"]
        if type(stock) is not int or not 0 <= stock <= 1000000:
            return "Invalid stock quantity"

    for field, limit in (("description", 500), ("category", 50)):
        if field in data:
            value = data[field]
            if not isinstance(value, str) or len(value) > limit:
                return f"Invalid {field}"

    return None
