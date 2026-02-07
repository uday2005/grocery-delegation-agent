# 📍 MCP Locations - Exact File & Line Numbers

## Quick Navigation Guide

If you want to understand MCP, read these files in this order:

1. **START**: `MCP_QUICKREF.md` (2 min read - the TL;DR)
2. **VISUAL**: `MCP_VISUAL_FLOW.md` (5 min read - see the flow)
3. **DEEP**: `MCP_EXPLANATION.md` (10 min read - understand why)
4. **CODE**: Use this guide to find exact locations

---

## MCP in Your Code - Exact Locations

### File 1: `agent/mock_mcp.py` ← THIS IS THE MCP

```
Lines 1-20: Class definition and methods
  ├─ Line 1: class MockMCP:
  ├─ Line 2:     def __init__(self, catalog):
  ├─ Line 5:     def search_item(self, item_key):    ← MCP METHOD #1
  ├─ Line 9:     def get_price(self, item_key):
  └─ Line 13:    def add_to_cart(self, item_key, qty):  ← MCP METHOD #2

Lines 22-48: Test data (MCP catalogs)
  ├─ Line 22: zepto_catalog = { ... }
  ├─ Line 30: blinkit_catalog = { ... }
  └─ Line 38: bigbasket_catalog = { ... }
```

**What it is:** The MCP definition. This class simulates a store API.

**Key methods:**
- `search_item()` - Query MCP for item data
- `add_to_cart()` - Execute purchase via MCP

---

### File 2: `agent/price_comparison.py` ← WHERE MCPs ARE USED

```
Lines 1-10: Class definition
  └─ Line 5: def __init__(self, store_mcps: Dict):
     Line 10:     self.stores = store_mcps  ← Stores the MCPs

Lines 12-21: Method that QUERIES MCPs
  ├─ Line 12: def search_item(self, item_key: str):
  ├─ Line 18: for store_name, mcp in self.stores.items():
  │   └─ Line 19: item_data = mcp.search_item(item_key)  ← MCP CALL #1
  └─ This method loops through all MCPs and calls search_item()

Lines 24-44: Method that USES MCP RESULTS
  ├─ Line 24: def find_best_price(self, item_key: str):
  ├─ Line 25: all_results = self.search_item(item_key)  ← Uses MCP results
  └─ Lines 26-39: Processes prices from MCP calls

Lines 47-65: Method for shopping lists
  ├─ Line 47: def compare_shopping_list(self, items: List[str]):
  └─ Calls search_item() which calls MCPs
```

**What happens:**
1. PriceComparisonEngine receives MCPs in __init__()
2. When you call search_item(), it loops through MCPs
3. For each MCP, it calls `mcp.search_item()` - **MCP CALL #1**
4. Collects prices from all MCPs
5. Returns comparison result

**MCP calls in this file:** Line 19 `mcp.search_item(item_key)`

---

### File 3: `agent/delegation_enforcer.py` ← VALIDATES BEFORE MCP

```
Lines 1-50: DelegationRule class (stores rules)

Lines 51-120: DelegationEnforcer class
  ├─ Line 70: def validate_action(self, owner, delegate, action):
  │   ├─ Line 85: Check store whitelist
  │   ├─ Line 91: Check category whitelist
  │   ├─ Line 99: Check budget
  │   ├─ Line 103: Check per-item limit
  │   └─ Line 107: Return validation result
  │
  └─ Important: NO MCP CALLS HERE!
     This is where agent access is GATED.
```

**What it does:**
- Validates actions BEFORE they reach MCP
- If validation passes → allowed=True → MCP can be called
- If validation fails → allowed=False → MCP is NEVER called

**MCP calls in this file:** NONE! (That's the point - it gates MCP access)

---

### File 4: `agent/demo_simple.py` ← WHERE MCPs ARE CREATED

```
Lines 1-5: Imports
  └─ Line 5: from mock_mcp import MockMCP  ← Import MCP class

Lines 7-30: Function to CREATE MCPs
  ├─ Line 7: def setup_mock_stores():
  ├─ Lines 9-21: Define three catalogs (test data)
  ├─ Line 23: "zepto": MockMCP(zepto_catalog),    ← Create MCP #1
  ├─ Line 24: "blinkit": MockMCP(blinkit_catalog), ← Create MCP #2
  ├─ Line 25: "bigbasket": MockMCP(bigbasket_catalog), ← Create MCP #3
  │
  └─ Line 28: return { ... }  ← Dictionary of MCPs

Lines 37-40: USAGE in demo
  ├─ Line 37: mcp_servers = setup_mock_stores()  ← Create MCPs
  ├─ Line 38: price_engine = PriceComparisonEngine(mcp_servers)
  │           ↓ Pass MCPs to engine
  └─ Engine now has access to all MCPs

Lines 50-70: Demo that USES MCPs
  ├─ Line 50: comparison = price_engine.compare_shopping_list(items)
  │           ↓ This queries MCPs internally
  └─ Line 53: Prints results from MCP queries
```

**What it does:**
1. Creates MockMCP instances
2. Stores them in a dictionary
3. Passes to PriceComparisonEngine
4. Engine can now query MCPs

---

### File 5: `agent/langchain_agent.py` ← ORCHESTRATES MCP ACCESS

```
Lines 1-35: Class definition
  ├─ Line 17: def __init__(self, ..., mcp_servers: Dict, ...):
  ├─ Line 25: self.mcp_servers = mcp_servers  ← Store MCPs
  └─ Line 28: self.price_engine = price_engine  ← Has MCPs

Lines 37-60: Main shopping method
  ├─ Line 41: comparison = self.price_engine.compare_shopping_list(items)
  │           ↓ This queries MCPs (MCP CALL #1)
  │
  ├─ Lines 45-55: For each item
  │   ├─ Line 46: action = {...}  ← Create action
  │   ├─ Line 47: validation = self.enforcer.validate_action(...)
  │   │           ↓ Enforcer validates (NO MCP)
  │   │
  │   ├─ Lines 48-55: if validation["allowed"]:
  │   │   └─ Line 50: store_mcp = self.mcp_servers[store]
  │   │             Line 51: store_mcp.add_to_cart(...)  ← MCP CALL #2
  │   │             ↓ ONLY called if enforcer approves
  │   │
  │   └─ Lines 52-54: else: print blocked message
  │                   ↓ NO MCP CALL
  │
  └─ This is the SECURITY IN ACTION
```

**What it does:**
1. Receives MCPs in constructor
2. Passes them to price_engine (which queries them)
3. For purchases: Validates with enforcer FIRST
4. Only calls MCP if enforcer approves

**MCP calls in this file:**
- Indirect: Line 41 via price_engine
- Direct: Line 51 `store_mcp.add_to_cart(...)`

---

### File 6: `agent/demo.py` ← FULL DEMO WITH LLM

```
Lines 1-50: Same setup as demo_simple.py
  ├─ Line 8: from mock_mcp import MockMCP
  ├─ Lines 11-45: def setup_mock_stores():
  │   ├─ Create three MockMCP instances (same as demo_simple)
  │   └─ Return dictionary of MCPs
  │
  └─ Usage: Lines 53-54
     ├─ mcp_servers = setup_mock_stores()
     └─ price_engine = PriceComparisonEngine(mcp_servers)

Lines 130-150: Demo scenarios
  └─ Each queries MCPs via price_engine
```

**What it does:** Same as demo_simple.py but with Ollama LLM integration

---

### File 7: `agent/tools.py` ← LangChain TOOL DEFINITIONS

```
Lines 1-100: Tool creation
  ├─ Line 5: def create_grocery_tools(price_engine, decision_engine, mcp_servers, ...):
  │          ↓ Receives MCPs as parameter
  │
  ├─ Lines 20-50: Tool: search_item
  │   ├─ Line 42: for mcp in mcp_servers.values():
  │   │   └─ Line 43: item_data = mcp.search_item(item_key)  ← MCP CALL
  │   └─ Tools use MCPs through price_engine
  │
  └─ Other tools that reference mcp_servers
```

**What it does:** Defines LangChain tools that can query MCPs

---

### File 8: `agent/decision_engine.py` ← USES MCPs VIA PRICE ENGINE

```
Lines 1-100: Decision engine
  ├─ Line 4: from mock_mcp import MockMCP  ← Import MCP class
  │
  ├─ Lines 63-85: Test block
  │   ├─ Line 76: zepto = MockMCP(zepto_catalog)    ← Create MCP
  │   ├─ Line 77: blinkit = MockMCP(blinkit_catalog) ← Create MCP
  │   ├─ Line 78: bigbasket = MockMCP(bigbasket_catalog) ← Create MCP
  │   │
  │   ├─ Line 79: store_mcps = {...}  ← Dictionary of MCPs
  │   │
  │   ├─ Line 83: price_engine = PriceComparisonEngine(store_mcps)
  │   │           ↓ Pass MCPs to engine
  │   │
  │   └─ Queries via price_engine (which uses MCPs)
```

**What it does:** Uses MCPs indirectly through price_engine

---

## Summary Table

| File | Line(s) | Role | MCP Activity |
|------|---------|------|---|
| `mock_mcp.py` | 1-48 | **Defines MCP** | Classes & test data |
| `demo_simple.py` | 7-28 | **Creates MCPs** | `MockMCP()` instances |
| `demo_simple.py` | 37-38 | **Passes to engine** | `PriceComparisonEngine(mcp_servers)` |
| `price_comparison.py` | 5-10 | **Stores MCPs** | `self.stores = store_mcps` |
| `price_comparison.py` | 18-19 | **Queries MCPs** | `mcp.search_item()` ← **MCP CALL #1** |
| `delegation_enforcer.py` | 70 | **Validates before MCP** | No MCP calls (gates access) |
| `langchain_agent.py` | 25 | **Stores MCPs** | `self.mcp_servers = mcp_servers` |
| `langchain_agent.py` | 50-51 | **Executes via MCP** | `mcp.add_to_cart()` ← **MCP CALL #2** |
| `tools.py` | 42-43 | **Tool uses MCPs** | `mcp.search_item()` |
| `demo.py` | 11-45 | **Creates MCPs** | Same as demo_simple.py |

---

## MCP Call Stack (When Code Runs)

```
demo_simple.py:37
  mcp_servers = setup_mock_stores()
      ↓ Creates MockMCP instances
      ↓ Returns dict: {"zepto": MCP, "blinkit": MCP, ...}
      
demo_simple.py:38
  price_engine = PriceComparisonEngine(mcp_servers)
      ↓ Stores MCPs in self.stores
      
demo_simple.py:50
  comparison = price_engine.compare_shopping_list(items)
      ↓ Calls price_engine.search_item(item)
         price_comparison.py:18-19
         for store, mcp in self.stores.items():
            item_data = mcp.search_item(item)  ← MCP CALL #1
         ↓ Returns {"zepto": {...}, "blinkit": {...}, ...}
      
      ↓ Returns comparison result
      
Later (if agent wants to purchase):
  validation = enforcer.validate_action(...)
      ↓ delegation_enforcer.py:70
      ↓ Checks all rules
      ↓ Returns {"allowed": True/False}
      
  if validation["allowed"]:
      langchain_agent.py:50-51
      store_mcp = mcp_servers[store]
      store_mcp.add_to_cart(item)  ← MCP CALL #2
      ↓ Order placed!
```

---

## The Three Key MCP Lines

### MCP Call #1: Query for Prices
```python
# price_comparison.py, line 19
item_data = mcp.search_item(item_key)
```
**What:** Asks MCP "What is the price of milk?"
**Returns:** {"price": 65, "category": "dairy"}

### MCP Call #2: Execute Purchase
```python
# langchain_agent.py, line 51
store_mcp.add_to_cart(item_key, qty)
```
**What:** Tells MCP "Add milk to cart"
**Returns:** {"success": True} (if allowed)

### The Gate Between Them
```python
# delegation_enforcer.py, line 70
validation = self.validate_action(owner, delegate, action)
```
**What:** Checks if purchase is allowed
**Before MCP Call #2**

---

## How to Find MCP Usage in Your Code

1. **Search for `mcp` in your editor:**
   - Ctrl+Shift+F (or Cmd+Shift+F on Mac)
   - Search: `mcp`
   - You'll find all references

2. **Key patterns to look for:**
   - `MockMCP(...)` - Creating MCP
   - `mcp.search_item()` - Querying MCP
   - `mcp.add_to_cart()` - Executing via MCP
   - `self.stores` or `self.mcp_servers` - Storing MCPs

3. **The security gate:**
   - Look for `enforcer.validate_action()` right before `mcp.` calls

---

## What You Need to Know

1. **MockMCP is in `mock_mcp.py`** - It's the interface to stores
2. **MCPs are created in `demo_simple.py`** - One per store
3. **MCPs are queried in `price_comparison.py`** - To find prices
4. **MCPs are gated by enforcer** - Validation before execution
5. **MCPs are executed in `langchain_agent.py`** - If allowed

**That's the entire MCP story in your system.** 🎯

---

*Use this guide to navigate your codebase and understand where MCP appears!*
