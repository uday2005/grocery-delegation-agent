"""
Delegation Enforcer - Controls what delegated agents can do
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta

class DelegationRule:
    """Defines rules for a delegated agent"""
    
    def __init__(self, owner: str, delegate: str, 
                 allowed_stores: List[str] = None,
                 allowed_categories: List[str] = None,
                 max_total_budget: float = float('inf'),
                 max_per_item: float = float('inf'),
                 time_window_hours: int = 24):
        """
        Create a delegation rule
        
        Args:
            owner: Owner's name/ID
            delegate: Delegate's name/ID
            allowed_stores: List of allowed stores (e.g., ['zepto', 'blinkit'])
            allowed_categories: List of allowed categories (e.g., ['dairy', 'bakery'])
            max_total_budget: Maximum total spending
            max_per_item: Maximum per item price
            time_window_hours: Time window for delegation (hours)
        """
        self.owner = owner
        self.delegate = delegate
        self.allowed_stores = allowed_stores or []
        self.allowed_categories = allowed_categories or []
        self.max_total_budget = max_total_budget
        self.max_per_item = max_per_item
        self.time_window_hours = time_window_hours
        self.created_at = datetime.now()
        self.expires_at = datetime.now() + timedelta(hours=time_window_hours)
    
    def is_valid(self) -> bool:
        """Check if rule is still valid (not expired)"""
        return datetime.now() < self.expires_at
    
    def validate_action(self, action: Dict) -> tuple[bool, str]:
        """
        Validate an action against this rule
        
        Returns: (is_valid, reason)
        """
        # Check if rule is expired
        if not self.is_valid():
            return False, "Delegation rule has expired"
        
        # Check store
        if self.allowed_stores:
            stores_in_action = action.get('stores', [])
            for store in stores_in_action:
                if store not in self.allowed_stores:
                    return False, f"Store '{store}' not in allowed list: {self.allowed_stores}"
        
        # Check category
        if self.allowed_categories:
            items = action.get('items', [])
            for item in items:
                category = item.get('category')
                if category and category not in self.allowed_categories:
                    return False, f"Category '{category}' not allowed. Allowed: {self.allowed_categories}"
        
        # Check per-item budget
        items = action.get('items', [])
        for item in items:
            price = item.get('price', 0)
            if price > self.max_per_item:
                return False, f"Item price ₹{price} exceeds max per-item limit ₹{self.max_per_item}"
        
        # Check total budget
        total_cost = action.get('total_cost', 0)
        if total_cost > self.max_total_budget:
            return False, f"Total cost ₹{total_cost} exceeds budget ₹{self.max_total_budget}"
        
        return True, "Action approved"


class DelegationEnforcer:
    """Enforces delegation rules"""
    
    def __init__(self, rules: List[DelegationRule] = None):
        """
        Initialize enforcer with rules
        
        Args:
            rules: List of DelegationRule objects
        """
        self.rules = rules or []
        self.action_log = []
    
    def add_rule(self, rule: DelegationRule):
        """Add a delegation rule"""
        self.rules.append(rule)
    
    def find_rule(self, owner: str, delegate: str) -> Optional[DelegationRule]:
        """Find rule for owner-delegate pair"""
        for rule in self.rules:
            if rule.owner == owner and rule.delegate == delegate:
                return rule
        return None
    
    def validate_action(self, owner: str, delegate: str, action: Dict) -> Dict:
        """
        Validate an action by a delegate on behalf of owner
        
        Args:
            owner: Owner's name/ID
            delegate: Delegate's name/ID
            action: Action to validate (dict with items, stores, total_cost, etc.)
        
        Returns:
            {
                "allowed": bool,
                "reason": str,
                "owner": str,
                "delegate": str,
                "action": dict
            }
        """
        # Find rule
        rule = self.find_rule(owner, delegate)
        if not rule:
            result = {
                "allowed": False,
                "reason": f"No delegation rule found for {owner} -> {delegate}",
                "owner": owner,
                "delegate": delegate
            }
            self.action_log.append(result)
            return result
        
        # Validate action against rule
        is_valid, reason = rule.validate_action(action)
        
        result = {
            "allowed": is_valid,
            "reason": reason,
            "owner": owner,
            "delegate": delegate,
            "action": action
        }
        
        self.action_log.append(result)
        return result
    
    def validate_delegation(self, owner: str, delegate: str, comparison: Dict) -> bool:
        """
        Validate a shopping delegation
        
        Args:
            owner: Owner's name
            delegate: Delegate's name
            comparison: Price comparison result from PriceComparisonEngine
        
        Returns:
            bool: True if valid, False otherwise
        """
        # Find rule
        rule = self.find_rule(owner, delegate)
        if not rule:
            return False
        
        # Build action from comparison
        action = {
            "items": [
                {
                    "name": item['item_name'],
                    "price": item['best_price'],
                    "category": item.get('category', 'unknown'),
                    "store": item['best_store']
                }
                for item in comparison.get('items', [])
            ],
            "stores": comparison.get('stores_needed', []),
            "total_cost": comparison.get('total_cost', 0)
        }
        
        # Validate
        is_valid, reason = rule.validate_action(action)
        return is_valid
    
    def get_action_log(self) -> List[Dict]:
        """Get action log"""
        return self.action_log
    
    def print_action_log(self):
        """Print action log"""
        print("\n" + "=" * 80)
        print("DELEGATION ENFORCER LOG")
        print("=" * 80)
        for i, log in enumerate(self.action_log, 1):
            print(f"\n{i}. {log.get('owner', 'N/A')} -> {log.get('delegate', 'N/A')}")
            print(f"   Allowed: {'✅ YES' if log['allowed'] else '❌ NO'}")
            print(f"   Reason: {log['reason']}")