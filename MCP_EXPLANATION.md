# 🔌 Where is MCP and How We Use It

## Quick Answer

**MCP = "Model Context Protocol"** - It's the interface between your agent and real-world actions (like placing orders on Zepto, Blinkit, BigBasket).

---

## The Problem MCP Solves

```
❌ WRONG WAY:
Agent → (decides what to do) → Directly calls Zepto API
                               ↓
                         Order placed immediately!
                         (Agent could bypass rules)

✅ RIGHT WAY:
Agent → (decides what to do) → Delegation Enforcer
                               ↓
                          (Checks rules)
                               ↓
                         ✅ APPROVED / ❌ REJECTED
                               ↓
                              MCP → Zepto API
                                    (only if approved)
```

---

## Where is MCP in Your Code?

### 1. **`mock_mcp.py`** ← THIS IS YOUR MCP

```python
class MockMCP:
    """Simulates a real MCP server (like Zepto, Blinkit API)"""
    
    def search_item(self, item_key):
        # Return: {"name": "...", "price": 150, "category": "dairy"}
        pass
    
    def add_to_cart(self, item):
        # Would place actual order in real MCP
        pass
```

**What it does:**
- Simulates what Zepto/Blinkit API would return
- Has fake store data (prices, items, categories)
- Used for TESTING before connecting real APIs

### 2. **Where MCP is Created** (`demo.py`, `demo_simple.py`)

```python
# Step 1: Create mock MCP servers
zepto = MockMCP(zepto_catalog)      # Simulates Zepto API
blinkit = MockMCP(blinkit_catalog)  # Simulates Blinkit API
bigbasket = MockMCP(bigbasket_catalog)  # Simulates BigBasket API

mcp_servers = {
    "zepto": zepto,
    "blinkit": blinkit,
    "bigbasket": bigbasket
}

# Step 2: Pass to price engine
price_engine = PriceComparisonEngine(mcp_servers)
```

### 3. **Where MCP is Used** (in `price_comparison.py`)

```python
class PriceComparisonEngine:
    def __init__(self, store_mcps: Dict):
        self.stores = store_mcps  # Dictionary of MCP servers
    
    def find_best_price(self, item_key):
        # Query each MCP server
        for store_name, mcp in self.stores.items():
            item_data = mcp.search_item(item_key)  # ← MCP call
            # item_data = {"price": 150, "category": "dairy"}
            
            # Find cheapest option across all MCPs
```

### 4. **Where Enforcement Happens** (CRITICAL!)

```
Agent wants to place order
         ↓
Delegation Enforcer validates rules
         ↓
✅ If ALL rules pass → Send to MCP
❌ If ANY rule fails → BLOCK, never touch MCP
         ↓
Only approved actions reach the MCP servers
```

---

## The Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         AGENT LAYER                          │
│  (LangChain Agent + LLM reasoning - can be flexible)         │
│                                                               │
│  "I should buy milk from Zepto for ₹150"                     │
└─────────────────────────────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────┐
│                   ENFORCEMENT LAYER ⭐ THE KEY               │
│  (DelegationEnforcer - STRICT, no exceptions)                │
│                                                               │
│  Check rules:                                                │
│    ✓ Is Zepto whitelisted?                                  │
│    ✓ Is dairy allowed?                                      │
│    ✓ Is ₹150 within budget?                                 │
│    ✓ Is current time in allowed window?                     │
│                                                               │
│  Result: ALLOWED=True/False                                  │
└─────────────────────────────────────────────────────────────┘
                             ↓
                    ┌────────────────┐
                    │ ALLOWED=True?  │
                    └────────────────┘
                    ↙              ↘
            ✅ YES              ❌ NO
              ↓                  ↓
         ┌─────────┐        ┌──────────┐
         │   MCP   │        │  BLOCKED │
         │ (Action)│        │  (Log)   │
         └─────────┘        └──────────┘
              ↓
    Zepto API executes order
```

---

## Your Data Flow with MCP

### Demo Scenario: Buy milk and bread

```
1️⃣ AGENT DECIDES
   "Let me search for milk and bread across stores"
   
2️⃣ QUERIES MCP SERVERS (in price_comparison.py)
   ┌─ zepto.search_item("amul_milk_1l")     → {"price": 150, ...}
   ├─ blinkit.search_item("amul_milk_1l")   → {"price": 145, ...}
   └─ bigbasket.search_item("amul_milk_1l") → {"price": 160, ...}
   
   Best price found: Blinkit ₹145 ✅

3️⃣ CREATES ACTION
   action = {
       "type": "purchase",
       "store": "blinkit",
       "item": "amul_milk_1l",
       "price": 145
   }

4️⃣ ENFORCER VALIDATES
   validation = enforcer.validate_action("john", "assistant", action)
   
   Checks:
   ✓ Is "blinkit" in allowed_stores? YES
   ✓ Is "dairy" in allowed_categories? YES
   ✓ Is ₹145 ≤ max_total? YES
   ✓ Is ₹145 ≤ max_per_item? YES
   ✓ Is now in time_window? YES
   
   Result: {"allowed": True, "reason": "All checks passed"}

5️⃣ EXECUTE VIA MCP
   Since allowed=True:
   blinkit_mcp.add_to_cart("amul_milk_1l", 145)
   → Order placed on Blinkit!
   
6️⃣ IF ENFORCER SAYS NO
   If any rule failed:
   → NEVER call MCP
   → NEVER place order
   → Return: {"allowed": False, "reason": "..."}
```

---

## Real MCP vs Mock MCP

### Mock MCP (What You Have Now)
```python
class MockMCP:
    """For testing - returns fake data"""
    def search_item(self, item):
        if item == "milk":
            return {"price": 150, "category": "dairy"}
        # Hardcoded test data
```

**When to use:**
- ✅ Testing your system logic
- ✅ Demo without APIs
- ✅ Development/quick testing

### Real MCP (When You Connect to Real APIs)
```python
class ZeptoMCP:
    """Real connection to Zepto API"""
    def search_item(self, item):
        response = requests.get(f"https://zepto.api/search?q={item}")
        return response.json()
    
    def add_to_cart(self, item, price):
        # Actually places order on Zepto
        response = requests.post(f"https://zepto.api/cart/add", ...)
        return response.json()
```

**When to use:**
- ✅ Production environment
- ✅ Real orders with real APIs
- ✅ Integration with actual stores

---

## How to Swap Mock → Real

### Now (With Mock)
```python
from mock_mcp import MockMCP

zepto_mcp = MockMCP(zepto_catalog)  # Returns fake data
```

### Later (With Real API)
```python
from zepto_client import ZeptoMCP

zepto_mcp = ZeptoMCP(api_key="...", enforce_rules=True)  # Real API
```

**The beauty:** Your agent code doesn't change! Just swap the MCP implementation.

---

## Why This Matters for Your Hackathon

### 1. Shows Understanding of Agent Architecture
✅ You understand the **3-layer model**:
- Reasoning layer (Agent)
- Enforcement layer (Enforcer)
- Action layer (MCP)

### 2. Shows Real-World Integration Path
✅ Your code **actually connects** to stores:
- Mock MCPs for testing
- Can plug in real APIs later
- Not just theoretical

### 3. Demonstrates Safety Boundary
✅ **Enforcer controls MCP access**:
- Agent can reason freely
- But enforcement boundary controls what actually happens
- Actions are validated before MCP execution

---

## Summary Table

| Component | Purpose | Used Where | Current State |
|-----------|---------|-----------|---|
| `MockMCP` class | Simulate store APIs | `mock_mcp.py` | ✅ Working (test data) |
| Store MCPs | Represent Zepto/Blinkit/BigBasket | `mcp_servers` dict | ✅ Mock (ready for real) |
| `PriceComparisonEngine` | Query MCPs for prices | `price_comparison.py` | ✅ Uses mock MCPs |
| `DelegationEnforcer` | **Guard before MCP** | `delegation_enforcer.py` | ✅ Blocks invalid actions |
| Real MCP APIs | **Future: actual APIs** | Not yet connected | 🔄 Ready to integrate |

---

## The Key Insight

```
┌─────────────────┐
│     AGENT       │  ← Can be smart, flexible, uses LLM
│   (Reasoning)   │
└────────┬────────┘
         ↓
┌────────────────────────┐
│  DELEGATION ENFORCER   │  ← MUST be strict, logical, rule-based
│   (Rule enforcement)   │     NO BYPASSES
└────────┬───────────────┘
         ↓
┌────────────────────────┐
│   MCP SERVERS          │  ← Only receives approved actions
│  (Actions/APIs)        │     Acts as execution layer
└────────────────────────┘
```

**This is why your system is strong:**
- Reasoning is separate from enforcement
- Enforcement is separate from execution
- Clear boundaries prevent agent hijacking
- Rules are ALWAYS checked before action

---

## Your Next Step

When you record your video, explain:

1. **What is MCP?** 
   > "It's the interface to real-world actions - like the Zepto API"

2. **Where is it?**
   > "In `mock_mcp.py` for testing, real APIs when deployed"

3. **Why does it matter?**
   > "Because the Enforcer sits BETWEEN the agent and MCP. Agent decides what to do, but MCP only executes if Enforcer approves. This is the security boundary."

4. **How do we use it?**
   > "Agent queries MCPs for prices, Enforcer validates rules, MCP executes only approved actions."

This shows judges you understand:
- ✅ Agent architecture
- ✅ Real API integration
- ✅ Security boundaries
- ✅ Separation of concerns

---

*Now you know where MCP is and why it matters!* 🚀
