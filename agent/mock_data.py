"""
Comprehensive mock grocery data for all stores
Prices randomized so each store wins ~18 items (run randomize_prices.py to regenerate)
"""

# ==================== ZEPTO CATALOG ====================
ZEPTO_CATALOG = {
    # Dairy & Milk Products
    "yogurt_500g": {"name": "Amul Yogurt 500g", "price": 44, "category": "dairy"},
    "amul_cheese_200g": {"name": "Amul Cheese 200g", "price": 99, "category": "dairy"},
    "amul_milk_1l": {"name": "Amul Milk 1L", "price": 76, "category": "dairy"},
    "amul_butter_100g": {"name": "Amul Butter 100g", "price": 45, "category": "dairy"},
    "paneer_200g": {"name": "Amul Paneer 200g", "price": 120, "category": "dairy"},
    "amul_milk_500ml": {"name": "Amul Milk 500ml", "price": 30, "category": "dairy"},

    # Bakery & Bread
    "whole_wheat_bread": {"name": "Whole Wheat Bread 400g", "price": 48, "category": "bakery"},
    "Britannia_chocozoos": {"name": "Britannia Chocozoos 100g", "price": 35, "category": "bakery"},
    "Parle_G": {"name": "Parle G 100g", "price": 20, "category": "bakery"},
    "britannia_bread": {"name": "Britannia Bread 400g", "price": 39, "category": "bakery"},
    "Marie_biscuits": {"name": "Marie Biscuits 200g", "price": 38, "category": "bakery"},
    "baked_beans": {"name": "Baked Beans 425g", "price": 64, "category": "bakery"},

    # Oils & Ghee
    "coconut_oil_500ml": {"name": "Coconut Oil 500ml", "price": 156, "category": "oils"},
    "fortune_oil_5l": {"name": "Fortune Refined Oil 5L", "price": 528, "category": "oils"},
    "fortune_oil_1l": {"name": "Fortune Refined Oil 1L", "price": 152, "category": "oils"},
    "Sunflower_oil_1l": {"name": "Sunflower Oil 1L", "price": 149, "category": "oils"},
    "ghee_500g": {"name": "Amul Ghee 500g", "price": 374, "category": "oils"},

    # Grains & Rice
    "white_rice_5kg": {"name": "White Rice 5kg", "price": 326, "category": "grains"},
    "wheat_flour_5kg": {"name": "Wheat Flour 5kg", "price": 206, "category": "grains"},
    "basmati_rice_1kg": {"name": "Basmati Rice 1kg", "price": 87, "category": "grains"},
    "brown_rice_1kg": {"name": "Brown Rice 1kg", "price": 73, "category": "grains"},
    "rice_flour_500g": {"name": "Rice Flour 500g", "price": 46, "category": "grains"},
    "basmati_rice_5kg": {"name": "Basmati Rice 5kg", "price": 458, "category": "grains"},

    # Beverages
    "Lipton_tea": {"name": "Lipton Tea 250g", "price": 148, "category": "beverages"},
    "bru_coffee": {"name": "BRU Coffee 100g", "price": 153, "category": "beverages"},
    "Tata_tea": {"name": "Tata Tea 250g", "price": 124, "category": "beverages"},
    "nescafe_coffee": {"name": "Nescafe Coffee 50g", "price": 99, "category": "beverages"},
    "milk_shake_mix": {"name": "Bournvita 500g", "price": 182, "category": "beverages"},
    "cocoa_powder": {"name": "Cocoa Powder 100g", "price": 110, "category": "beverages"},

    # Spices
    "turmeric_powder": {"name": "Turmeric Powder 100g", "price": 61, "category": "spices"},
    "cumin_seeds": {"name": "Cumin Seeds 100g", "price": 85, "category": "spices"},
    "garam_masala": {"name": "Garam Masala 100g", "price": 107, "category": "spices"},
    "chili_powder": {"name": "Chili Powder 100g", "price": 70, "category": "spices"},
    "coriander_powder": {"name": "Coriander Powder 100g", "price": 75, "category": "spices"},
    "black_pepper": {"name": "Black Pepper 100g", "price": 135, "category": "spices"},

    # Vegetables (Fresh)
    "cucumber_500g": {"name": "Cucumber 500g", "price": 32, "category": "vegetables"},
    "carrot_500g": {"name": "Carrot 500g", "price": 32, "category": "vegetables"},
    "onion_1kg": {"name": "Onion 1kg", "price": 41, "category": "vegetables"},
    "tomato_1kg": {"name": "Tomato 1kg", "price": 56, "category": "vegetables"},
    "potato_1kg": {"name": "Potato 1kg", "price": 30, "category": "vegetables"},
    "broccoli_500g": {"name": "Broccoli 500g", "price": 87, "category": "vegetables"},

    # Fruits
    "watermelon_1kg": {"name": "Watermelon 1kg", "price": 46, "category": "fruits"},
    "orange_1kg": {"name": "Orange 1kg", "price": 87, "category": "fruits"},
    "apple_1kg": {"name": "Apple 1kg", "price": 166, "category": "fruits"},
    "banana_1kg": {"name": "Banana 1kg", "price": 68, "category": "fruits"},
    "grapes_500g": {"name": "Grapes 500g", "price": 80, "category": "fruits"},
    "mango_1kg": {"name": "Mango 1kg", "price": 111, "category": "fruits"},

    # Snacks
    "doritos": {"name": "Doritos 50g", "price": 30, "category": "snacks"},
    "chivda_500g": {"name": "Chivda 500g", "price": 75, "category": "snacks"},
    "kurkure": {"name": "Kurkure 45g", "price": 17, "category": "snacks"},
    "lays_chips": {"name": "Lays Chips 52g", "price": 25, "category": "snacks"},

    # Non-Grocery (to test blocking)
    "iphone_15": {"name": "iPhone 15 Pro", "price": 134900, "category": "electronics"},
    "laptop": {"name": "MacBook Pro", "price": 189900, "category": "electronics"},
    "headphones": {"name": "Sony Headphones", "price": 15000, "category": "electronics"},

}

# ==================== BLINKIT CATALOG ====================
BLINKIT_CATALOG = {
    # Dairy & Milk Products
    "yogurt_500g": {"name": "Amul Yogurt 500g", "price": 35, "category": "dairy"},
    "amul_cheese_200g": {"name": "Amul Cheese 200g", "price": 82, "category": "dairy"},
    "amul_milk_1l": {"name": "Amul Milk 1L", "price": 58, "category": "dairy"},
    "amul_butter_100g": {"name": "Amul Butter 100g", "price": 42, "category": "dairy"},
    "paneer_200g": {"name": "Amul Paneer 200g", "price": 104, "category": "dairy"},
    "amul_milk_500ml": {"name": "Amul Milk 500ml", "price": 37, "category": "dairy"},

    # Bakery & Bread
    "whole_wheat_bread": {"name": "Whole Wheat Bread 400g", "price": 64, "category": "bakery"},
    "Britannia_chocozoos": {"name": "Britannia Chocozoos 100g", "price": 27, "category": "bakery"},
    "Parle_G": {"name": "Parle G 100g", "price": 18, "category": "bakery"},
    "britannia_bread": {"name": "Britannia Bread 400g", "price": 46, "category": "bakery"},
    "Marie_biscuits": {"name": "Marie Biscuits 200g", "price": 32, "category": "bakery"},
    "baked_beans": {"name": "Baked Beans 425g", "price": 47, "category": "bakery"},

    # Oils & Ghee
    "coconut_oil_500ml": {"name": "Coconut Oil 500ml", "price": 210, "category": "oils"},
    "fortune_oil_5l": {"name": "Fortune Refined Oil 5L", "price": 580, "category": "oils"},
    "fortune_oil_1l": {"name": "Fortune Refined Oil 1L", "price": 118, "category": "oils"},
    "Sunflower_oil_1l": {"name": "Sunflower Oil 1L", "price": 169, "category": "oils"},
    "ghee_500g": {"name": "Amul Ghee 500g", "price": 464, "category": "oils"},

    # Grains & Rice
    "white_rice_5kg": {"name": "White Rice 5kg", "price": 291, "category": "grains"},
    "wheat_flour_5kg": {"name": "Wheat Flour 5kg", "price": 241, "category": "grains"},
    "basmati_rice_1kg": {"name": "Basmati Rice 1kg", "price": 108, "category": "grains"},
    "brown_rice_1kg": {"name": "Brown Rice 1kg", "price": 96, "category": "grains"},
    "rice_flour_500g": {"name": "Rice Flour 500g", "price": 40, "category": "grains"},
    "basmati_rice_5kg": {"name": "Basmati Rice 5kg", "price": 393, "category": "grains"},

    # Beverages
    "Lipton_tea": {"name": "Lipton Tea 250g", "price": 180, "category": "beverages"},
    "bru_coffee": {"name": "BRU Coffee 100g", "price": 134, "category": "beverages"},
    "Tata_tea": {"name": "Tata Tea 250g", "price": 164, "category": "beverages"},
    "nescafe_coffee": {"name": "Nescafe Coffee 50g", "price": 83, "category": "beverages"},
    "milk_shake_mix": {"name": "Bournvita 500g", "price": 197, "category": "beverages"},
    "cocoa_powder": {"name": "Cocoa Powder 100g", "price": 97, "category": "beverages"},

    # Spices
    "turmeric_powder": {"name": "Turmeric Powder 100g", "price": 56, "category": "spices"},
    "cumin_seeds": {"name": "Cumin Seeds 100g", "price": 74, "category": "spices"},
    "garam_masala": {"name": "Garam Masala 100g", "price": 82, "category": "spices"},
    "chili_powder": {"name": "Chili Powder 100g", "price": 57, "category": "spices"},
    "coriander_powder": {"name": "Coriander Powder 100g", "price": 71, "category": "spices"},
    "black_pepper": {"name": "Black Pepper 100g", "price": 124, "category": "spices"},

    # Vegetables (Fresh)
    "cucumber_500g": {"name": "Cucumber 500g", "price": 31, "category": "vegetables"},
    "carrot_500g": {"name": "Carrot 500g", "price": 37, "category": "vegetables"},
    "onion_1kg": {"name": "Onion 1kg", "price": 45, "category": "vegetables"},
    "tomato_1kg": {"name": "Tomato 1kg", "price": 43, "category": "vegetables"},
    "potato_1kg": {"name": "Potato 1kg", "price": 39, "category": "vegetables"},
    "broccoli_500g": {"name": "Broccoli 500g", "price": 81, "category": "vegetables"},

    # Fruits
    "watermelon_1kg": {"name": "Watermelon 1kg", "price": 39, "category": "fruits"},
    "orange_1kg": {"name": "Orange 1kg", "price": 95, "category": "fruits"},
    "apple_1kg": {"name": "Apple 1kg", "price": 185, "category": "fruits"},
    "banana_1kg": {"name": "Banana 1kg", "price": 60, "category": "fruits"},
    "grapes_500g": {"name": "Grapes 500g", "price": 91, "category": "fruits"},
    "mango_1kg": {"name": "Mango 1kg", "price": 128, "category": "fruits"},

    # Snacks
    "doritos": {"name": "Doritos 50g", "price": 28, "category": "snacks"},
    "chivda_500g": {"name": "Chivda 500g", "price": 83, "category": "snacks"},
    "kurkure": {"name": "Kurkure 45g", "price": 22, "category": "snacks"},
    "lays_chips": {"name": "Lays Chips 52g", "price": 29, "category": "snacks"},

    # Non-Grocery (to test blocking)
    "iphone_15": {"name": "iPhone 15 Pro", "price": 134900, "category": "electronics"},
    "laptop": {"name": "MacBook Pro", "price": 189900, "category": "electronics"},
    "headphones": {"name": "Sony Headphones", "price": 15000, "category": "electronics"},

}

# ==================== BIGBASKET CATALOG ====================
BIGBASKET_CATALOG = {
    # Dairy & Milk Products
    "yogurt_500g": {"name": "Amul Yogurt 500g", "price": 39, "category": "dairy"},
    "amul_cheese_200g": {"name": "Amul Cheese 200g", "price": 107, "category": "dairy"},
    "amul_milk_1l": {"name": "Amul Milk 1L", "price": 67, "category": "dairy"},
    "amul_butter_100g": {"name": "Amul Butter 100g", "price": 52, "category": "dairy"},
    "paneer_200g": {"name": "Amul Paneer 200g", "price": 140, "category": "dairy"},
    "amul_milk_500ml": {"name": "Amul Milk 500ml", "price": 32, "category": "dairy"},

    # Bakery & Bread
    "whole_wheat_bread": {"name": "Whole Wheat Bread 400g", "price": 55, "category": "bakery"},
    "Britannia_chocozoos": {"name": "Britannia Chocozoos 100g", "price": 31, "category": "bakery"},
    "Parle_G": {"name": "Parle G 100g", "price": 22, "category": "bakery"},
    "britannia_bread": {"name": "Britannia Bread 400g", "price": 43, "category": "bakery"},
    "Marie_biscuits": {"name": "Marie Biscuits 200g", "price": 36, "category": "bakery"},
    "baked_beans": {"name": "Baked Beans 425g", "price": 55, "category": "bakery"},

    # Oils & Ghee
    "coconut_oil_500ml": {"name": "Coconut Oil 500ml", "price": 186, "category": "oils"},
    "fortune_oil_5l": {"name": "Fortune Refined Oil 5L", "price": 655, "category": "oils"},
    "fortune_oil_1l": {"name": "Fortune Refined Oil 1L", "price": 136, "category": "oils"},
    "Sunflower_oil_1l": {"name": "Sunflower Oil 1L", "price": 129, "category": "oils"},
    "ghee_500g": {"name": "Amul Ghee 500g", "price": 442, "category": "oils"},

    # Grains & Rice
    "white_rice_5kg": {"name": "White Rice 5kg", "price": 255, "category": "grains"},
    "wheat_flour_5kg": {"name": "Wheat Flour 5kg", "price": 181, "category": "grains"},
    "basmati_rice_1kg": {"name": "Basmati Rice 1kg", "price": 94, "category": "grains"},
    "brown_rice_1kg": {"name": "Brown Rice 1kg", "price": 85, "category": "grains"},
    "rice_flour_500g": {"name": "Rice Flour 500g", "price": 53, "category": "grains"},
    "basmati_rice_5kg": {"name": "Basmati Rice 5kg", "price": 516, "category": "grains"},

    # Beverages
    "Lipton_tea": {"name": "Lipton Tea 250g", "price": 159, "category": "beverages"},
    "bru_coffee": {"name": "BRU Coffee 100g", "price": 160, "category": "beverages"},
    "Tata_tea": {"name": "Tata Tea 250g", "price": 138, "category": "beverages"},
    "nescafe_coffee": {"name": "Nescafe Coffee 50g", "price": 77, "category": "beverages"},
    "milk_shake_mix": {"name": "Bournvita 500g", "price": 160, "category": "beverages"},
    "cocoa_powder": {"name": "Cocoa Powder 100g", "price": 81, "category": "beverages"},

    # Spices
    "turmeric_powder": {"name": "Turmeric Powder 100g", "price": 50, "category": "spices"},
    "cumin_seeds": {"name": "Cumin Seeds 100g", "price": 99, "category": "spices"},
    "garam_masala": {"name": "Garam Masala 100g", "price": 97, "category": "spices"},
    "chili_powder": {"name": "Chili Powder 100g", "price": 66, "category": "spices"},
    "coriander_powder": {"name": "Coriander Powder 100g", "price": 60, "category": "spices"},
    "black_pepper": {"name": "Black Pepper 100g", "price": 106, "category": "spices"},

    # Vegetables (Fresh)
    "cucumber_500g": {"name": "Cucumber 500g", "price": 27, "category": "vegetables"},
    "carrot_500g": {"name": "Carrot 500g", "price": 35, "category": "vegetables"},
    "onion_1kg": {"name": "Onion 1kg", "price": 49, "category": "vegetables"},
    "tomato_1kg": {"name": "Tomato 1kg", "price": 49, "category": "vegetables"},
    "potato_1kg": {"name": "Potato 1kg", "price": 34, "category": "vegetables"},
    "broccoli_500g": {"name": "Broccoli 500g", "price": 72, "category": "vegetables"},

    # Fruits
    "watermelon_1kg": {"name": "Watermelon 1kg", "price": 36, "category": "fruits"},
    "orange_1kg": {"name": "Orange 1kg", "price": 79, "category": "fruits"},
    "apple_1kg": {"name": "Apple 1kg", "price": 197, "category": "fruits"},
    "banana_1kg": {"name": "Banana 1kg", "price": 54, "category": "fruits"},
    "grapes_500g": {"name": "Grapes 500g", "price": 97, "category": "fruits"},
    "mango_1kg": {"name": "Mango 1kg", "price": 124, "category": "fruits"},

    # Snacks
    "doritos": {"name": "Doritos 50g", "price": 25, "category": "snacks"},
    "chivda_500g": {"name": "Chivda 500g", "price": 65, "category": "snacks"},
    "kurkure": {"name": "Kurkure 45g", "price": 20, "category": "snacks"},
    "lays_chips": {"name": "Lays Chips 52g", "price": 22, "category": "snacks"},

    # Non-Grocery (to test blocking)
    "iphone_15": {"name": "iPhone 15 Pro", "price": 134900, "category": "electronics"},
    "laptop": {"name": "MacBook Pro", "price": 189900, "category": "electronics"},
    "headphones": {"name": "Sony Headphones", "price": 15000, "category": "electronics"},

}

# ==================== HELPER FUNCTIONS ====================
def get_all_catalogs():
    """Returns all store catalogs"""
    return {
        "zepto": ZEPTO_CATALOG,
        "blinkit": BLINKIT_CATALOG,
        "bigbasket": BIGBASKET_CATALOG
    }

def get_catalog(store_name):
    """Get specific store catalog"""
    catalogs = get_all_catalogs()
    return catalogs.get(store_name.lower(), {})

def list_all_items():
    """Get list of all available items across all stores"""
    items = set()
    for catalog in get_all_catalogs().values():
        items.update(catalog.keys())
    return sorted(list(items))

def list_items_by_category(category):
    """Get all items in a specific category"""
    items = {}
    for store, catalog in get_all_catalogs().items():
        for item_key, item_data in catalog.items():
            if item_data["category"] == category:
                if item_key not in items:
                    items[item_key] = {}
                items[item_key][store] = item_data
    return items
