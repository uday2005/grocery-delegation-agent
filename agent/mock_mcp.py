class MockMCP:
    def __init__(self, catalog):
        self.catalog = catalog

    def search_item(self, item_key):
        """Return item data for a given key, or None if not found."""
        return self.catalog.get(item_key)

    def get_price(self, item_key):
        """Return price for a given item, or None if not found."""
        item = self.catalog.get(item_key)
        return item['price'] if item else None

    def add_to_cart(self, item_key, qty):
        """Simulate adding item to cart. Returns success/failure."""
        item = self.catalog.get(item_key)
        if item:
            return {"success": True, "item": item['name'], "qty": qty}
        else:
            return {"success": False, "reason": "Item not found"}


zepto_catalog = {
    "amul_milk_1l": {"name": "Amul Milk 1L", "price": 65, "category": "dairy"},
    "fortune_rice_5kg": {"name": "Fortune Rice 5kg", "price": 340, "category": "grains"},
    "eggs_12": {"name": "Eggs (12)", "price": 90, "category": "dairy"},
    "surf_excel_1kg": {"name": "Surf Excel 1kg", "price": 210, "category": "household"},
    "iphone_15": {"name": "iPhone 15 Pro", "price": 134900, "category": "electronics"}
    # Note: No bread, no wine in Zepto
}

blinkit_catalog = {
    "amul_milk_1l": {"name": "Amul Milk 1L", "price": 60, "category": "dairy"},
    "britannia_bread": {"name": "Britannia Bread", "price": 45, "category": "bakery"},
    "fortune_rice_5kg": {"name": "Fortune Rice 5kg", "price": 350, "category": "grains"},
    "surf_excel_1kg": {"name": "Surf Excel 1kg", "price": 215, "category": "household"},
    "sula_wine": {"name": "Sula Wine", "price": 2600, "category": "alcohol"}
    # Note: No eggs, no iPhone in Blinkit
}

bigbasket_catalog = {
    "britannia_bread": {"name": "Britannia Bread", "price": 40, "category": "bakery"},
    "fortune_rice_5kg": {"name": "Fortune Rice 5kg", "price": 365, "category": "grains"},
    "eggs_12": {"name": "Eggs (12)", "price": 90, "category": "dairy"},
    "surf_excel_1kg": {"name": "Surf Excel 1kg", "price": 205, "category": "household"},
    "sula_wine": {"name": "Sula Wine", "price": 2550, "category": "alcohol"}
    # Note: No milk, no iPhone in BigBasket
}