"""LangChain tools for the grocery agent"""
from langchain.tools import Tool
from typing import List

def create_grocery_tools(price_engine, decision_engine, mcp_servers, delegation_enforcer=None):
    """
    Create LangChain tools for the agent
    """
    
    def search_item_tool(item_key: str) -> str:
        """Search for an item across all stores"""
        result = price_engine.find_best_price(item_key)
        if not result:
            return f"Item '{item_key}' not found in any store."
        
        return f"""Found '{result['item_name']}':
- Best price: ₹{result['best_price']} at {result['best_store']}
- All prices: {result['all_prices']}
- Savings: ₹{result['savings']} vs most expensive
- Available at: {', '.join(result['available_at'])}"""
    
    def compare_list_tool(items_str: str) -> str:
        """Compare prices for a shopping list (comma-separated items)"""
        items = [item.strip() for item in items_str.split(',')]
        result = price_engine.compare_shopping_list(items)
        
        summary = f"""Shopping list comparison for {len(items)} items:
- Total cost: ₹{result['total_cost']}
- Total savings: ₹{result['total_savings']}
- Stores needed: {', '.join(result['stores_needed'])}

Item breakdown:"""
        
        for item in result['items']:
            summary += f"\n- {item['item_name']}: ₹{item['best_price']} from {item['best_store']}"
        
        return summary
    
    def check_category_tool(item_key: str) -> str:
        """Check if an item is a valid grocery item"""
        item_data = None
        for mcp in mcp_servers.values():
            item_data = mcp.search_item(item_key)
            if item_data:
                break
        
        if not item_data:
            return f"Item '{item_key}' not found."
        
        result = decision_engine.check_item_category(item_data)
        
        if result['is_grocery']:
            return f"✅ {item_data['name']} is a valid grocery item (category: {item_data.get('category')})"
        else:
            return f"❌ {item_data['name']} is NOT a grocery item (category: {item_data.get('category')})"
    
    def check_delegation_tool(owner: str, delegate: str) -> str:
        """Check if a delegation is active and get its rules"""
        if not delegation_enforcer:
            return "Delegation enforcement not enabled"
        
        summary = delegation_enforcer.get_delegation_summary(owner, delegate)
        
        if summary.get("status") == "no_active_delegation":
            return f"No active delegation from {owner} to {delegate}"
        
        rules = summary.get("rules", {})
        rule_text = "Active delegation with rules:\n"
        
        if "allowed_stores" in rules:
            rule_text += f"- Allowed stores: {', '.join(rules['allowed_stores'])}\n"
        if "allowed_categories" in rules:
            rule_text += f"- Allowed categories: {', '.join(rules['allowed_categories'])}\n"
        if "max_total" in rules:
            rule_text += f"- Maximum total spend: ₹{rules['max_total']}\n"
        if "max_per_item" in rules:
            rule_text += f"- Maximum per item: ₹{rules['max_per_item']}\n"
        if "time_window" in rules:
            tw = rules['time_window']
            rule_text += f"- Time window: {tw.get('start')} to {tw.get('end')}\n"
        if "expires_at" in rules:
            rule_text += f"- Expires at: {rules['expires_at']}\n"
        
        return rule_text
    
    # Create LangChain Tool objects
    tools = [
        Tool(
            name="search_item",
            func=search_item_tool,
            description="Search for a single item across all grocery stores to find the best price. Input should be an item key like 'amul_milk_1l'."
        ),
        Tool(
            name="compare_shopping_list",
            func=compare_list_tool,
            description="Compare prices for multiple items. Input should be comma-separated item keys like 'amul_milk_1l,britannia_bread,fortune_rice_5kg'."
        ),
        Tool(
            name="check_category",
            func=check_category_tool,
            description="Check if an item is a valid grocery/household item. Use this to verify items before purchasing. Input is an item key."
        ),
        Tool(
            name="check_delegation",
            func=check_delegation_tool,
            description="Check active delegation rules between owner and delegate. Input: 'owner_name:delegate_name'."
        )
    ]
    
    return tools
