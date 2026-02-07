from typing import Dict, List
from langchain_community.llms import Ollama
from price_comparison import PriceComparisonEngine
from mock_mcp import MockMCP

class DecisionEngine:
    """Makes intelligent decisions about shopping"""
    def __init__(self, llm):
        self.llm = llm

    def decide_shopping_strategy(self, comparison_result: Dict, user_preferences: Dict = None) -> Dict:
        """
        Decide optimal shopping strategy
        Args:
            comparison_result: Output from PriceComparisonEngine.compare_shopping_list()
            user_preferences: Optional dict like {"prefer": "savings" | "convenience"}
        Returns:
            Dict with strategy, recommendation, reasoning
        """
        preferences = user_preferences or {"prefer": "savings"}
        prompt = f"""You are a smart grocery shopping assistant.\n\nShopping list comparison:\n- Total cost: ₹{comparison_result['total_cost']}\n- Potential savings: ₹{comparison_result['total_savings']}\n- Stores needed: {comparison_result['stores_needed']}\n- Number of stores: {comparison_result['num_stores']}\n\nUser preference: {preferences['prefer']}\n\nDecide the best strategy. Respond in this format:\nStrategy: [multi_store OR single_store]\nRecommendation: [one sentence recommendation]\nReasoning: [brief explanation]\n"""
        response = self.llm.invoke(prompt)
        lines = response.strip().split('\n')
        decision = {
            "strategy": "multi_store",
            "recommendation": comparison_result['summary'],
            "reasoning": response,
            "raw_llm_response": response
        }
        for line in lines:
            if line.startswith("Strategy:"):
                decision["strategy"] = "multi_store" if "multi" in line.lower() else "single_store"
            elif line.startswith("Recommendation:"):
                decision["recommendation"] = line.replace("Recommendation:", "").strip()
        return decision

    def check_item_category(self, item: Dict) -> Dict:
        """
        Use LLM to verify if item is appropriate for grocery shopping
        """
        prompt = f"""Item: {item['name']}\nCategory: {item.get('category', 'unknown')}\nPrice: ₹{item['price']}\n\nIs this a typical grocery/household item? Answer ONLY with:\nYES - if it's groceries, household essentials, food, dairy, etc.\nNO - if it's electronics, furniture, luxury items, alcohol, etc.\n\nAnswer:"""
        response = self.llm.invoke(prompt).strip().upper()
        return {
            "item": item['name'],
            "is_grocery": "YES" in response,
            "llm_response": response
        }

    def explain_decision(self, comparison: Dict, blocked: bool, reason: str = None) -> str:
        """
        Generate human-friendly explanation for why something happened
        """
        if not blocked:
            prompt = f"""Explain in one friendly sentence why this shopping decision is good:\n\nItems: {len(comparison['items'])} items\nTotal cost: ₹{comparison['total_cost']}\nSavings: ₹{comparison['total_savings']}\nStores: {', '.join(comparison['stores_needed'])}\n\nExplanation:"""
        else:
            prompt = f"""Explain in one friendly sentence why this purchase was blocked:\n\nReason: {reason}\n\nMake it clear but not harsh. Explanation:"""
        return self.llm.invoke(prompt).strip()

# TEST IT
if __name__ == "__main__":
    import json

    # Setup mock MCPs
    zepto_catalog = {
        "amul_milk_1l": {"name": "Amul Milk 1L", "price": 65, "category": "dairy"},
        "britannia_bread": {"name": "Britannia Bread", "price": 42, "category": "bakery"}
    }
    blinkit_catalog = {
        "amul_milk_1l": {"name": "Amul Milk 1L", "price": 60, "category": "dairy"},
        "britannia_bread": {"name": "Britannia Bread", "price": 45, "category": "bakery"}
    }
    bigbasket_catalog = {
        "amul_milk_1l": {"name": "Amul Milk 1L", "price": 70, "category": "dairy"},
        "britannia_bread": {"name": "Britannia Bread", "price": 40, "category": "bakery"}
    }
    zepto = MockMCP(zepto_catalog)
    blinkit = MockMCP(blinkit_catalog)
    bigbasket = MockMCP(bigbasket_catalog)
    store_mcps = {"zepto": zepto, "blinkit": blinkit, "bigbasket": bigbasket}

    # Setup LLM and engines
    llm = Ollama(model="qwen3:4b", temperature=0.3)
    price_engine = PriceComparisonEngine(store_mcps)
    engine = DecisionEngine(llm)

    # Get price comparison output
    comparison = price_engine.compare_shopping_list(["amul_milk_1l", "britannia_bread"])
    print("Price comparison output:")
    print(json.dumps(comparison, indent=2))

    # Pass to LLM via DecisionEngine
    decision = engine.decide_shopping_strategy(comparison, {"prefer": "savings"})
    print("\nLLM Decision output:")
    print(json.dumps(decision, indent=2))

    # Test category check
    item = {"name": "iPhone 15 Pro", "price": 134900, "category": "electronics"}
    result = engine.check_item_category(item)
    print("\nCategory check:")
    print(result)

    # Test explanation
    explanation = engine.explain_decision(comparison, blocked=False)
    print("\nExplanation:")
    print(explanation)
