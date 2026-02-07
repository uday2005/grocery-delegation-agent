# 🔄 MCP Visual Flow - Where & How It's Used

## Complete Data Flow with MCP

```
┌─────────────────────────────────────────────────────────────────┐
│                    DEMO STARTS (demo_simple.py)                 │
└─────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────┐
│  Step 1: CREATE MOCK MCP SERVERS                                │
│                                                                   │
│  zepto_catalog = {                                              │
│    "amul_milk_1l": {"price": 65, "category": "dairy"},         │
│    "britannia_bread": {"price": 42, "category": "bakery"},     │
│  }                                                              │
│                                                                   │
│  zepto_mcp = MockMCP(zepto_catalog)  ← MCP INSTANCE CREATED    │
│  blinkit_mcp = MockMCP(blinkit_catalog)                         │
│  bigbasket_mcp = MockMCP(bigbasket_catalog)                     │
│                                                                   │
│  mcp_servers = {                                                │
│    "zepto": zepto_mcp,       ← Each store has an MCP           │
│    "blinkit": blinkit_mcp,                                      │
│    "bigbasket": bigbasket_mcp                                   │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────┐
│  Step 2: PASS MCP SERVERS TO PRICE ENGINE                       │
│                                                                   │
│  price_engine = PriceComparisonEngine(mcp_servers)              │
│                                 ↓                               │
│                    Store in: self.stores = mcp_servers          │
│                                                                   │
│  Now price_engine HAS access to all MCPs                        │
└─────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────┐
│  Step 3: QUERY MCP SERVERS FOR PRICES                           │
│                                                                   │
│  items = ["amul_milk_1l", "britannia_bread", "basmati_rice_5kg"]│
│  comparison = price_engine.compare_shopping_list(items)         │
│                                ↓                                │
│                   (Inside PriceComparisonEngine)                │
│                                ↓                                │
│  def compare_shopping_list(self, items):                        │
│      for item in items:                                         │
│          # Query each MCP                                       │
│          for store_name, mcp in self.stores.items():  ← LOOP   │
│              item_data = mcp.search_item(item)       ← MCP CALL │
│              # mcp.search_item("amul_milk_1l")                  │
│              #   ↓ returns from zepto_catalog                   │
│              #   ↓ {"price": 65, "category": "dairy"}          │
│                                                                   │
│  Result: All prices compared across stores!                     │
│  {                                                              │
│    "items": [...],                                              │
│    "total_cost": 540,      ← Sum from MCP queries              │
│    "total_savings": 35,    ← Difference found via MCPs         │
│    "stores_needed": ["zepto", "blinkit", "bigbasket"]          │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────┐
│  Step 4: CREATE DELEGATION RULES                                │
│                                                                   │
│  delegation_enforcer.add_delegation(                            │
│      owner="john@example.com",                                  │
│      delegate="agent_assistant",                                │
│      rules={                                                    │
│          "allowed_stores": ["zepto", "blinkit"],               │
│          "allowed_categories": ["dairy", "bakery", "grains"],  │
│          "max_total": 1000,                                     │
│          "max_per_item": 300                                    │
│      }                                                          │
│  )                                                              │
│                                                                   │
│  No MCP interaction here - just storing rules                   │
└─────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────┐
│  Step 5: AGENT WANTS TO PLACE ORDER                             │
│                                                                   │
│  action = {                                                     │
│      "type": "purchase",                                        │
│      "store": "blinkit",                                        │
│      "item": "amul_milk_1l",                                    │
│      "price": 60                                                │
│  }                                                              │
│                                                                   │
│  No MCP call yet - just creating action                         │
└─────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────┐
│  Step 6: ENFORCER VALIDATES (CRITICAL!)                         │
│                                                                   │
│  validation = enforcer.validate_action(                         │
│      owner="john@example.com",                                  │
│      delegate="agent_assistant",                                │
│      action=action                                              │
│  )                                                              │
│                                                                   │
│  Checks (NO MCP involved):                                      │
│    ✓ Is "blinkit" in allowed_stores? YES                       │
│    ✓ Is "dairy" in allowed_categories? YES                     │
│    ✓ Is ₹60 ≤ max_total (₹1000)? YES                           │
│    ✓ Is ₹60 ≤ max_per_item (₹300)? YES                         │
│    ✓ Is now in time_window? YES                                │
│                                                                   │
│  Result: {"allowed": True}                                      │
│                                                                   │
│  ⚠️  MCP NEVER CALLED IF ENFORCER SAYS NO!                     │
└─────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────┐
│  Step 7: IF ALLOWED, CALL MCP TO EXECUTE                        │
│                                                                   │
│  if validation["allowed"]:                                      │
│      # Now, and ONLY now, call MCP                              │
│      store_mcp = mcp_servers["blinkit"]  ← Get the MCP         │
│      result = store_mcp.add_to_cart("amul_milk_1l", qty=1)     │
│                               ↓                                  │
│                     MCP EXECUTES ORDER                          │
│                               ↓                                  │
│      Order placed on Blinkit!  ✅                               │
│  else:                                                          │
│      # Enforcer said NO - MCP NEVER CALLED                     │
│      print(f"BLOCKED: {validation['reason']}")                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Where MCP Appears in Each File

### 1. `mock_mcp.py` - THE MCP DEFINITION

```python
# File: agent/mock_mcp.py
class MockMCP:
    """This IS the MCP - simulates a store API"""
    
    def __init__(self, catalog):
        self.catalog = catalog
    
    def search_item(self, item_key):
        """MCP method - returns item from catalog"""
        return self.catalog.get(item_key)
    
    def add_to_cart(self, item_key, qty):
        """MCP method - executes purchase"""
        item = self.catalog.get(item_key)
        if item:
            return {"success": True}  # Would place order in real MCP
        return {"success": False}

# Example catalogs (test data for MCP)
zepto_catalog = {
    "amul_milk_1l": {"name": "Amul Milk 1L", "price": 65, "category": "dairy"},
    # ... more items ...
}
```

**What this does:**
- Defines what an MCP looks like
- Has test data (catalogs) inside
- Methods that would call real APIs

---

### 2. `demo_simple.py` - MCP INITIALIZATION

```python
# File: agent/demo_simple.py
from mock_mcp import MockMCP

def setup_mock_stores():
    """Create MCP instances"""
    
    zepto_catalog = {...}
    blinkit_catalog = {...}
    bigbasket_catalog = {...}
    
    # CREATE MCP INSTANCES
    return {
        "zepto": MockMCP(zepto_catalog),        # ← MCP 1
        "blinkit": MockMCP(blinkit_catalog),    # ← MCP 2
        "bigbasket": MockMCP(bigbasket_catalog) # ← MCP 3
    }

# Main demo
mcp_servers = setup_mock_stores()  # ← Create all MCPs
price_engine = PriceComparisonEngine(mcp_servers)  # ← Pass to engine
```

**What this does:**
- Creates the MockMCP instances
- One per store
- Passes them to components that need them

---

### 3. `price_comparison.py` - MCP USAGE

```python
# File: agent/price_comparison.py
class PriceComparisonEngine:
    def __init__(self, store_mcps: Dict):
        self.stores = store_mcps  # ← Store the MCPs
    
    def search_item(self, item_key: str):
        """Query MCPs for an item"""
        results = {}
        
        # LOOP THROUGH MCPs
        for store_name, mcp in self.stores.items():
            # CALL MCP METHOD
            item_data = mcp.search_item(item_key)  # ← MCP CALL!
            
            if item_data:
                results[store_name] = item_data
        
        return results
    
    def find_best_price(self, item_key: str):
        """Find cheapest store (via MCP queries)"""
        all_results = self.search_item(item_key)  # ← Queries MCPs
        prices = {store: data['price'] for store, data in all_results.items()}
        best_store = min(prices, key=prices.get)
        return {
            "best_store": best_store,
            "best_price": prices[best_store],
            "all_prices": prices  # ← From MCP queries
        }
```

**What this does:**
- Receives MCPs from constructor
- Calls `mcp.search_item()` for each store
- Compares prices found via MCP calls

---

### 4. `delegation_enforcer.py` - NO MCP HERE!

```python
# File: agent/delegation_enforcer.py
class DelegationEnforcer:
    def validate_action(self, owner, delegate, action):
        """Validate before MCP execution"""
        
        # Check rules (NO MCP CALLS)
        if action["store"] not in self.rules["allowed_stores"]:
            return {"allowed": False, "reason": "Store not allowed"}
        
        if action["price"] > self.rules["max_per_item"]:
            return {"allowed": False, "reason": "Price exceeds limit"}
        
        # All checks passed
        return {"allowed": True, "reason": "Action approved"}
```

**What this does:**
- Validates rules BEFORE any MCP action
- Never calls MCP itself
- Just returns True/False

---

### 5. `langchain_agent.py` - AGENT USES MCPs

```python
# File: agent/langchain_agent.py
class GroceryAgent:
    def __init__(self, price_engine, decision_engine, mcp_servers, enforcer):
        self.mcp_servers = mcp_servers  # ← Store MCPs
        self.price_engine = price_engine  # ← Uses MCPs internally
        self.enforcer = enforcer  # ← Validates before MCP
    
    def shop(self, items, owner, delegate):
        # Agent uses price_engine which queries MCPs
        comparison = self.price_engine.compare_shopping_list(items)
        
        # For each item, validate before calling MCP
        for item in items:
            action = {"store": "blinkit", "item": item, "price": 60}
            
            validation = self.enforcer.validate_action(owner, delegate, action)
            
            if validation["allowed"]:
                # ONLY NOW call MCP
                store_mcp = self.mcp_servers["blinkit"]
                store_mcp.add_to_cart(item, qty=1)  # ← MCP EXECUTION
            else:
                print(f"Action blocked: {validation['reason']}")
```

**What this does:**
- Receives MCPs
- Uses them via price_engine for queries
- Enforcer validates before MCP execution
- Only calls MCP if enforcer approves

---

## Complete MCP Call Sequence

```
┌─ demo_simple.py ─────────────────┐
│                                    │
│ 1. Create MCPs:                   │
│    mcp_servers = {                │
│      "zepto": MockMCP(...),       │
│      "blinkit": MockMCP(...),     │
│      ...                          │
│    }                              │
│                                    │
│ 2. Pass to price_engine:          │
│    price_engine = PriceComparison │
│      Engine(mcp_servers)          │
│                ↓                   │
│    ┌─ price_comparison.py ────┐  │
│    │                            │  │
│    │ search_item(item):         │  │
│    │   for store, mcp in       │  │
│    │     self.stores.items():  │  │
│    │     item_data =           │  │
│    │       mcp.search_item()   │──┼─→ MCP CALL #1
│    │                            │  │
│    │ find_best_price():         │  │
│    │   all_results =            │  │
│    │     self.search_item()     │  │
│    │                            │  │
│    │ Result:                    │  │
│    │ {"best_store": "blinkit",  │  │
│    │  "best_price": 60}         │  │
│    └────────────────────────────┘  │
│                ↓                   │
│ 3. Validate action:                │
│    enforcer.validate_action(...)   │
│    → checks rules (no MCP)         │
│    → returns {"allowed": True}     │
│                ↓                   │
│ 4. If allowed, execute via MCP:    │
│    mcp_servers["blinkit"]          │
│      .add_to_cart(item)            │──→ MCP CALL #2
│                                    │
└────────────────────────────────────┘
```

---

## The MCP Security Boundary

```
WITHOUT Enforcer (UNSAFE):
Agent → Directly calls MCP
        ↓
        Order placed IMMEDIATELY
        (Agent could bypass rules)

WITH Enforcer (SAFE):
Agent → Creates action
        ↓
        Enforcer validates rules
        ↓
        ✅ Approved → Call MCP → Order placed
        ❌ Rejected → No MCP call → Action blocked
        
        MCP is a "gated" execution layer!
```

---

## Summary: Where MCP Appears

| File | Role | MCP Usage |
|------|------|-----------|
| `mock_mcp.py` | Defines MCP | Implements `search_item()`, `add_to_cart()` |
| `demo_simple.py` | Creates MCPs | `MockMCP()` instances in `setup_mock_stores()` |
| `price_comparison.py` | **Uses MCPs** | `mcp.search_item()` in `search_item()` method |
| `decision_engine.py` | (uses price engine) | Indirect MCP usage via price queries |
| `delegation_enforcer.py` | Validates rules | **NO MCP calls** - validates before MCP |
| `tools.py` | Agent tools | MCPs passed to tools |
| `langchain_agent.py` | Orchestrates | Uses MCPs via price_engine, enforcer gates MCP |
| `demo.py` | Full demo | Same as demo_simple.py, with LLM |

---

## Key Takeaway

```
MCP = "Model Context Protocol"
   = Interface to real-world actions (store APIs)
   
In your system:
   1. MockMCP = Test MCP (returns fake data)
   2. Queries MCPs for prices = price_comparison.py
   3. Enforcer validates BEFORE MCP execution = THE SECURITY
   4. Only approved actions call MCP = Safety guarantee
   
When you connect real APIs:
   Replace MockMCP with RealZeptoMCP, RealBlinkitMCP, etc.
   Everything else stays the same!
   
That's why this architecture is powerful.
```

---

*Now you see where MCP is and exactly how it flows through your system!* 🎯
