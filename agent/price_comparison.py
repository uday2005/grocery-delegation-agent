from typing import List, Dict, Optional
from pprint import pprint
class PriceComparisonEngine:
    """Compares prices across multiple stores"""
    def __init__(self, store_mcps: Dict):
        """
        Args:
            store_mcps: Dict of store_name -> MCP server instance
        """
        self.stores = store_mcps

    def search_item(self, item_key: str) -> Dict[str, Dict]:
        """
        Search for an item across all stores
        Returns: Dict of store_name -> item data
        """
        results = {}
        for store_name, mcp in self.stores.items():
            item_data = mcp.search_item(item_key)
            if item_data:
                results[store_name] = item_data
        return results

    def find_best_price(self, item_key: str) -> Optional[Dict]:
        """
        Find the store with the best price for an item
        Returns: Dict with best store, price, all prices, savings
        """
        all_results = self.search_item(item_key)
        if not all_results:
            return None
        prices = {store: data['price'] for store, data in all_results.items()}
        best_store = min(prices, key=prices.get)
        best_price = prices[best_store]
        max_price = max(prices.values())
        return {
            "item_key": item_key,
            "item_name": all_results[best_store]['name'],
            "best_store": best_store,
            "best_price": best_price,
            "all_prices": prices,
            "savings": max_price - best_price,
            "available_at": list(all_results.keys())
        }

    def compare_shopping_list(self, items: List[str]) -> Dict:
        """
        Compare prices for entire shopping list
        Returns: Dict with item comparisons, total cost, savings, stores needed
        """
        comparisons = []
        total_cost = 0
        total_savings = 0
        stores_used = set()
        for item_key in items:
            best_deal = self.find_best_price(item_key)
            if best_deal:
                comparisons.append(best_deal)
                total_cost += best_deal['best_price']
                total_savings += best_deal['savings']
                stores_used.add(best_deal['best_store'])
       
        return {
            "items": comparisons,
            "total_cost": total_cost,
            "total_savings": total_savings,
            "stores_needed": list(stores_used),
            "num_stores": len(stores_used),
            "summary": f"Best prices found across {len(stores_used)} store(s). Total savings: ₹{total_savings}"
        }

    def optimize_for_single_store(self, items: List[str]) -> Dict:
        """
        Find best single store for all items (convenience vs savings trade-off)
        Returns best single store even if not cheapest overall
        """
        store_totals = {}
        for store_name in self.stores.keys():
            total = 0
            missing_items = []
            for item_key in items:
                item_data = self.stores[store_name].search_item(item_key)
                if item_data:
                    total += item_data['price']
                else:
                    missing_items.append(item_key)
            if not missing_items:
                store_totals[store_name] = total
        if not store_totals:
            return {"error": "No single store has all items"}
        best_store = min(store_totals, key=store_totals.get)
        return {
            "best_single_store": best_store,
            "total_cost": store_totals[best_store],
            "all_store_totals": store_totals,
            "convenience_premium": store_totals[best_store] - min(store_totals.values())
        }

    # ...existing code...
    # ...existing code...

    def best_shopping_plan(self, items: List[str]) -> Dict:
        """
        Try to find best single store for all items.
        If not possible, find minimal set of stores that cover all items,
        and compare prices only across those stores.
        Returns: Dict with plan type, details, summary, and store_item_map.
        """
        single_store_result = self.optimize_for_single_store(items)
        if "error" not in single_store_result:
            single_store_result["plan_type"] = "single_store"
            single_store_result["summary"] = (
                f"All items available at {single_store_result['best_single_store'].capitalize()} for ₹{single_store_result['total_cost']}."
            )
            # Add store_item_map for single store
            store_item_map = {single_store_result['best_single_store']: [
                {"item_key": item, "item_name": self.stores[single_store_result['best_single_store']].search_item(item)['name'],
                 "price": self.stores[single_store_result['best_single_store']].search_item(item)['price']}
                for item in items if self.stores[single_store_result['best_single_store']].search_item(item)
            ]}
            single_store_result["store_item_map"] = store_item_map
            return single_store_result
        else:
            # ...existing minimal store logic...
            item_store_map = {item: [] for item in items}
            for store_name, mcp in self.stores.items():
                for item in items:
                    if mcp.search_item(item):
                        item_store_map[item].append(store_name)
            uncovered = set(items)
            chosen_stores = set()
            while uncovered:
                best_store = None
                best_covered = set()
                for store_name in self.stores.keys():
                    covered = {item for item in uncovered if store_name in item_store_map[item]}
                    if len(covered) > len(best_covered):
                        best_store = store_name
                        best_covered = covered
                if not best_store:
                    break
                chosen_stores.add(best_store)
                uncovered -= best_covered
            comparisons = []
            total_cost = 0
            total_savings = 0
            store_item_map = {}
            for item in items:
                prices = {}
                for store in chosen_stores:
                    item_data = self.stores[store].search_item(item)
                    if item_data:
                        prices[store] = item_data['price']
                if prices:
                    best_store = min(prices, key=prices.get)
                    best_price = prices[best_store]
                    max_price = max(prices.values())
                    comparisons.append({
                        "item_key": item,
                        "item_name": self.stores[best_store].search_item(item)['name'],
                        "best_store": best_store,
                        "best_price": best_price,
                        "all_prices": prices,
                        "savings": max_price - best_price,
                        "available_at": list(prices.keys())
                    })
                    total_cost += best_price
                    total_savings += max_price - best_price
                    # Add to store_item_map
                    store_item_map.setdefault(best_store, []).append({
                        "item_key": item,
                        "item_name": self.stores[best_store].search_item(item)['name'],
                        "price": best_price
                    })
            plan = {
                "plan_type": "multi_store_subset",
                "items": comparisons,
                "total_cost": total_cost,
                "total_savings": total_savings,
                "stores_needed": list(chosen_stores),
                "num_stores": len(chosen_stores),
                "summary": f"No single store has all items. Best prices found across {len(chosen_stores)} store(s), total cost: ₹{total_cost}.",
                "store_item_map": store_item_map
            }
            return plan

# ...existing code...

# ...existing code...
# ...existing class and methods...

if __name__ == "__main__":
    from mock_mcp import MockMCP

    zepto_catalog = {
    "amul_milk_1l": {"name": "Amul Milk 1L", "price": 65, "category": "dairy"},
    "fortune_rice_5kg": {"name": "Fortune Rice 5kg", "price": 340, "category": "grains"},
    "eggs_12": {"name": "Eggs (12)", "price": 90, "category": "dairy"},
    "surf_excel_1kg": {"name": "Surf Excel 1kg", "price": 210, "category": "household"},
    "iphone_15": {"name": "iPhone 15 Pro", "price": 144900, "category": "electronics"}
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

    # Create mock MCPs
    zepto = MockMCP(zepto_catalog)
    blinkit = MockMCP(blinkit_catalog)
    bigbasket = MockMCP(bigbasket_catalog)

    store_mcps = {
        "zepto": zepto,
        "blinkit": blinkit,
        "bigbasket": bigbasket
    }
# ...existing code...

if __name__ == "__main__":
    from mock_mcp import MockMCP

    # ...catalogs and MCP setup...

    engine = PriceComparisonEngine(store_mcps)

    items = ["amul_milk_1l", "britannia_bread", "eggs_12", "iphone_15"]
    print("------------------------------")
    plan = engine.best_shopping_plan(items)
    pprint(plan)
    if plan["plan_type"] == "single_store":
        print("Best shopping plan: Single Store")
        print(f"Store: {plan['best_single_store'].capitalize()}")
        print(f"Total cost: ₹{plan['total_cost']}")
        print(f"All store totals: {plan['all_store_totals']}")
        print(f"Convenience premium: ₹{plan['convenience_premium']}")
        print(plan["summary"])
    else:
        print("Best shopping plan: Multi Store")
        for item in plan["items"]:
            print(f"- {item['item_name']}: ₹{item['best_price']} at {item['best_store'].capitalize()} (Available at: {', '.join([s.capitalize() for s in item['available_at']])})")
        print(f"Total cost: ₹{plan['total_cost']}")
        print(f"Total savings: ₹{plan['total_savings']}")
        print(f"Stores needed: {', '.join([s.capitalize() for s in plan['stores_needed']])}")
        print(plan["summary"])
        
    