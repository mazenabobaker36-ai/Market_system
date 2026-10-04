def is_weighted_product(product: dict) -> bool:
    configured = product.get("is_weighted")
    if configured is not None:
        return bool(configured)

    text = " ".join(
        str(product.get(key) or "") for key in ("name", "category", "unit")
    ).lower()
    return any(term in text for term in (
        "كيلو", "كجم", "وزن", "جبنة", "جبن", "لحمة", "لحم", "دجاج",
        "سمك", "توابل", "بهارات", "مكسرات", "kg", "kilo", "cheese",
        "meat", "chicken", "spice", "nuts",
    ))
