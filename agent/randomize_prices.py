"""
Randomize mock data prices so each store wins roughly equally.
Run this once to update mock_data.py with realistic varied prices.
"""

import random
import re
from pathlib import Path

# Base prices (reference prices - roughly mid-range)
BASE_ITEMS = {
    # Dairy & Milk Products
    "amul_milk_1l": {"name": "Amul Milk 1L", "price": 65, "category": "dairy"},
    "amul_milk_500ml": {"name": "Amul Milk 500ml", "price": 33, "category": "dairy"},
    "amul_butter_100g": {"name": "Amul Butter 100g", "price": 46, "category": "dairy"},
    "amul_cheese_200g": {"name": "Amul Cheese 200g", "price": 95, "category": "dairy"},
    "yogurt_500g": {"name": "Amul Yogurt 500g", "price": 40, "category": "dairy"},
    "paneer_200g": {"name": "Amul Paneer 200g", "price": 120, "category": "dairy"},

    # Bakery & Bread
    "britannia_bread": {"name": "Britannia Bread 400g", "price": 43, "category": "bakery"},
    "baked_beans": {"name": "Baked Beans 425g", "price": 55, "category": "bakery"},
    "Marie_biscuits": {"name": "Marie Biscuits 200g", "price": 35, "category": "bakery"},
    "Britannia_chocozoos": {"name": "Britannia Chocozoos 100g", "price": 30, "category": "bakery"},
    "Parle_G": {"name": "Parle G 100g", "price": 20, "category": "bakery"},
    "whole_wheat_bread": {"name": "Whole Wheat Bread 400g", "price": 55, "category": "bakery"},

    # Oils & Ghee
    "fortune_oil_5l": {"name": "Fortune Refined Oil 5L", "price": 580, "category": "oils"},
    "fortune_oil_1l": {"name": "Fortune Refined Oil 1L", "price": 135, "category": "oils"},
    "Sunflower_oil_1l": {"name": "Sunflower Oil 1L", "price": 145, "category": "oils"},
    "ghee_500g": {"name": "Amul Ghee 500g", "price": 425, "category": "oils"},
    "coconut_oil_500ml": {"name": "Coconut Oil 500ml", "price": 180, "category": "oils"},

    # Grains & Rice
    "basmati_rice_5kg": {"name": "Basmati Rice 5kg", "price": 450, "category": "grains"},
    "basmati_rice_1kg": {"name": "Basmati Rice 1kg", "price": 95, "category": "grains"},
    "white_rice_5kg": {"name": "White Rice 5kg", "price": 280, "category": "grains"},
    "brown_rice_1kg": {"name": "Brown Rice 1kg", "price": 85, "category": "grains"},
    "wheat_flour_5kg": {"name": "Wheat Flour 5kg", "price": 210, "category": "grains"},
    "rice_flour_500g": {"name": "Rice Flour 500g", "price": 45, "category": "grains"},

    # Beverages
    "bru_coffee": {"name": "BRU Coffee 100g", "price": 150, "category": "beverages"},
    "nescafe_coffee": {"name": "Nescafe Coffee 50g", "price": 85, "category": "beverages"},
    "Lipton_tea": {"name": "Lipton Tea 250g", "price": 160, "category": "beverages"},
    "Tata_tea": {"name": "Tata Tea 250g", "price": 140, "category": "beverages"},
    "cocoa_powder": {"name": "Cocoa Powder 100g", "price": 95, "category": "beverages"},
    "milk_shake_mix": {"name": "Bournvita 500g", "price": 175, "category": "beverages"},

    # Spices
    "turmeric_powder": {"name": "Turmeric Powder 100g", "price": 55, "category": "spices"},
    "chili_powder": {"name": "Chili Powder 100g", "price": 65, "category": "spices"},
    "cumin_seeds": {"name": "Cumin Seeds 100g", "price": 85, "category": "spices"},
    "coriander_powder": {"name": "Coriander Powder 100g", "price": 70, "category": "spices"},
    "garam_masala": {"name": "Garam Masala 100g", "price": 95, "category": "spices"},
    "black_pepper": {"name": "Black Pepper 100g", "price": 120, "category": "spices"},

    # Vegetables
    "onion_1kg": {"name": "Onion 1kg", "price": 45, "category": "vegetables"},
    "tomato_1kg": {"name": "Tomato 1kg", "price": 50, "category": "vegetables"},
    "potato_1kg": {"name": "Potato 1kg", "price": 35, "category": "vegetables"},
    "carrot_500g": {"name": "Carrot 500g", "price": 35, "category": "vegetables"},
    "cucumber_500g": {"name": "Cucumber 500g", "price": 30, "category": "vegetables"},
    "broccoli_500g": {"name": "Broccoli 500g", "price": 80, "category": "vegetables"},

    # Fruits
    "apple_1kg": {"name": "Apple 1kg", "price": 180, "category": "fruits"},
    "banana_1kg": {"name": "Banana 1kg", "price": 60, "category": "fruits"},
    "orange_1kg": {"name": "Orange 1kg", "price": 85, "category": "fruits"},
    "mango_1kg": {"name": "Mango 1kg", "price": 120, "category": "fruits"},
    "watermelon_1kg": {"name": "Watermelon 1kg", "price": 40, "category": "fruits"},
    "grapes_500g": {"name": "Grapes 500g", "price": 90, "category": "fruits"},

    # Snacks
    "lays_chips": {"name": "Lays Chips 52g", "price": 25, "category": "snacks"},
    "kurkure": {"name": "Kurkure 45g", "price": 20, "category": "snacks"},
    "doritos": {"name": "Doritos 50g", "price": 28, "category": "snacks"},
    "chivda_500g": {"name": "Chivda 500g", "price": 75, "category": "snacks"},

    # Non-Grocery (electronics - same price everywhere)
    "iphone_15": {"name": "iPhone 15 Pro", "price": 134900, "category": "electronics"},
    "laptop": {"name": "MacBook Pro", "price": 189900, "category": "electronics"},
    "headphones": {"name": "Sony Headphones", "price": 15000, "category": "electronics"},
}

STORES = ["zepto", "blinkit", "bigbasket"]


def generate_random_prices():
    """
    Generate random prices for each store.
    For each item, one random store gets the CHEAPEST price (0.88-0.95x),
    another gets MID price (0.98-1.05x), last gets EXPENSIVE (1.05-1.15x).
    This ensures each store wins ~18 items out of 54.
    """
    random.seed(42)  # Reproducible but random-looking

    catalogs = {store: {} for store in STORES}

    item_keys = [k for k in BASE_ITEMS.keys() if BASE_ITEMS[k]["category"] != "electronics"]
    electronics_keys = [k for k in BASE_ITEMS.keys() if BASE_ITEMS[k]["category"] == "electronics"]

    # Shuffle items and assign cheapest store in round-robin to ensure balance
    shuffled_keys = list(item_keys)
    random.shuffle(shuffled_keys)

    for i, key in enumerate(shuffled_keys):
        base = BASE_ITEMS[key]
        base_price = base["price"]

        # Round-robin: each store gets cheapest for every 3rd item
        cheapest_store_idx = i % 3
        other_indices = [j for j in range(3) if j != cheapest_store_idx]
        random.shuffle(other_indices)
        mid_store_idx = other_indices[0]
        expensive_store_idx = other_indices[1]

        # Generate prices with meaningful differences
        cheap_price = max(round(base_price * random.uniform(0.85, 0.93)), 1)
        mid_price = max(round(base_price * random.uniform(0.97, 1.04)), 1)
        expensive_price = max(round(base_price * random.uniform(1.06, 1.18)), 1)

        # Make sure ordering is correct
        prices = sorted([cheap_price, mid_price, expensive_price])

        for idx, store in enumerate(STORES):
            item_data = {
                "name": base["name"],
                "category": base["category"],
            }
            if idx == cheapest_store_idx:
                item_data["price"] = prices[0]
            elif idx == mid_store_idx:
                item_data["price"] = prices[1]
            else:
                item_data["price"] = prices[2]

            catalogs[store][key] = item_data

    # Electronics: same price everywhere
    for key in electronics_keys:
        base = BASE_ITEMS[key]
        for store in STORES:
            catalogs[store][key] = {
                "name": base["name"],
                "price": base["price"],
                "category": base["category"],
            }

    return catalogs


def generate_mock_data_py(catalogs):
    """Generate the mock_data.py file content"""

    def format_catalog(catalog, var_name):
        lines = [f"{var_name} = {{"]
        
        # Group by category
        categories = {}
        for key, data in catalog.items():
            cat = data["category"]
            if cat not in categories:
                categories[cat] = []
            categories[cat].append((key, data))

        cat_labels = {
            "dairy": "Dairy & Milk Products",
            "bakery": "Bakery & Bread",
            "oils": "Oils & Ghee",
            "grains": "Grains & Rice",
            "beverages": "Beverages",
            "spices": "Spices",
            "vegetables": "Vegetables (Fresh)",
            "fruits": "Fruits",
            "snacks": "Snacks",
            "electronics": "Non-Grocery (to test blocking)",
        }

        for cat in ["dairy", "bakery", "oils", "grains", "beverages", "spices", "vegetables", "fruits", "snacks", "electronics"]:
            if cat not in categories:
                continue
            lines.append(f"    # {cat_labels.get(cat, cat)}")
            for key, data in categories[cat]:
                lines.append(
                    f'    "{key}": {{"name": "{data["name"]}", "price": {data["price"]}, "category": "{data["category"]}"}},')
            lines.append("")

        lines.append("}")
        return "\n".join(lines)

    content = '''"""
Comprehensive mock grocery data for all stores
Prices randomized so each store wins ~18 items (run randomize_prices.py to regenerate)
"""

# ==================== ZEPTO CATALOG ====================
'''
    content += format_catalog(catalogs["zepto"], "ZEPTO_CATALOG")

    content += '''

# ==================== BLINKIT CATALOG ====================
'''
    content += format_catalog(catalogs["blinkit"], "BLINKIT_CATALOG")

    content += '''

# ==================== BIGBASKET CATALOG ====================
'''
    content += format_catalog(catalogs["bigbasket"], "BIGBASKET_CATALOG")

    content += '''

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
'''

    return content


def main():
    print("🎲 Generating randomized prices...")
    catalogs = generate_random_prices()

    # Print distribution stats
    wins = {store: 0 for store in STORES}
    non_electronics = [k for k in BASE_ITEMS if BASE_ITEMS[k]["category"] != "electronics"]

    for key in non_electronics:
        prices = {store: catalogs[store][key]["price"] for store in STORES}
        cheapest = min(prices, key=lambda s: prices[s])
        wins[cheapest] += 1

    print(f"\n📊 Price distribution (out of {len(non_electronics)} grocery items):")
    for store, count in wins.items():
        print(f"   {store:12}: {count} cheapest items ({count/len(non_electronics)*100:.0f}%)")

    # Show some examples
    print(f"\n📋 Sample prices:")
    samples = ["amul_milk_1l", "britannia_bread", "basmati_rice_5kg", "apple_1kg", "bru_coffee", "onion_1kg"]
    print(f"   {'Item':<25} {'Zepto':>8} {'Blinkit':>8} {'BigBasket':>10}  {'Winner'}")
    print(f"   {'─'*25} {'─'*8} {'─'*8} {'─'*10}  {'─'*10}")
    for key in samples:
        z = catalogs["zepto"][key]["price"]
        b = catalogs["blinkit"][key]["price"]
        bb = catalogs["bigbasket"][key]["price"]
        cheapest = min([(z, "zepto"), (b, "blinkit"), (bb, "bigbasket")])[1]
        print(f"   {BASE_ITEMS[key]['name']:<25} ₹{z:>6} ₹{b:>6} ₹{bb:>8}  ← {cheapest}")

    # Write mock_data.py
    output_path = Path(__file__).parent / "mock_data.py"
    content = generate_mock_data_py(catalogs)
    output_path.write_text(content)

    print(f"\n✅ Written to {output_path}")
    print(f"   Now restart your bot/demo to use new prices!")


if __name__ == "__main__":
    main()