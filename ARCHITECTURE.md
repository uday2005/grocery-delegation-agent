# 🏗️ SYSTEM ARCHITECTURE - Complete Overview

## High-Level Architecture

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                    DELEGATED GROCERY SHOPPING ASSISTANT                      │
└──────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│ USER LAYER                                                                   │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  Owner (John)                    Delegate (Agent Assistant)                 │
│      │                                    │                                 │
│      ├─ Sets delegation rules             ├─ Requests shopping list        │
│      │  (budget, stores, categories)      │  (milk, bread, rice)           │
│      │                                    │                                 │
│      └──────────────┬────────────────────┘                                 │
│                     ↓                                                        │
└──────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│ AGENT LAYER (Reasoning - Can Think Freely)                                  │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────┐        │
│  │ LangChain Agent (langchain_agent.py)                            │        │
│  │  ├─ Uses ReAct reasoning                                        │        │
│  │  ├─ Invokes tools (search_item, compare_list, etc.)            │        │
│  │  └─ Generates explanations                                     │        │
│  └────────┬────────────────────┬──────────────────┬───────────────┘        │
│           │                    │                  │                        │
│           ↓                    ↓                  ↓                        │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│  │ Decision Engine  │  │ Price Comparison │  │ Delegation Check │         │
│  │ (LLM reasoning)  │  │ (Business logic) │  │ (Rule lookup)    │         │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘         │
│                                                                              │
└──────────┬───────────────────────────────────────────────────────────────────┘
           │ "Here's what I want to do..."
           ↓

┌──────────────────────────────────────────────────────────────────────────────┐
│ ENFORCEMENT LAYER (Security Boundary - STRICT RULES)                        │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────┐        │
│  │ DelegationEnforcer.validate_action() ⭐ CRITICAL METHOD          │        │
│  ├─────────────────────────────────────────────────────────────────┤        │
│  │                                                                 │        │
│  │  Check 1: Is action within delegation scope?                  │        │
│  │  ├─ Is delegation active? (not expired)                       │        │
│  │  └─ Does delegation exist? (owner ↔ delegate pair)           │        │
│  │                                                                 │        │
│  │  Check 2: Store Whitelist                                     │        │
│  │  ├─ Is each store in allowed_stores?                          │        │
│  │  └─ ❌ If not: BLOCK with "store_not_allowed" reason          │        │
│  │                                                                 │        │
│  │  Check 3: Category Validation                                 │        │
│  │  ├─ Is each item in allowed_categories?                       │        │
│  │  └─ ❌ If not: BLOCK with "category_not_allowed" reason       │        │
│  │                                                                 │        │
│  │  Check 4: Budget Limit                                        │        │
│  │  ├─ Is total_cost ≤ max_total?                                │        │
│  │  └─ ❌ If not: BLOCK with "budget_exceeded" reason            │        │
│  │                                                                 │        │
│  │  Check 5: Per-Item Price Limit                                │        │
│  │  ├─ Is each item price ≤ max_per_item?                        │        │
│  │  └─ ❌ If not: BLOCK with "item_price_exceeded" reason        │        │
│  │                                                                 │        │
│  │  Check 6: Time Window                                         │        │
│  │  ├─ Is current time within allowed window?                    │        │
│  │  └─ ❌ If not: BLOCK with "time_window_violated" reason       │        │
│  │                                                                 │        │
│  │  ✅ If ALL checks pass: APPROVE                               │        │
│  │                                                                 │        │
│  └─────────────────────────────────────────────────────────────────┘        │
│                                                                              │
│  Result: {                                                                   │
│    "allowed": true/false,  ← KEY DECISION                                  │
│    "reason": str,           ← WHY (for logging)                            │
│    "violation_type": str,   ← WHAT RULE BROKE (for debugging)             │
│    "owner": str,                                                             │
│    "delegate": str                                                           │
│  }                                                                           │
│                                                                              │
└──────────┬───────────────────────────────────────────────────────────────────┘
           │ ✅ Approved or ❌ Blocked
           ↓

┌──────────────────────────────────────────────────────────────────────────────┐
│ ACTION LAYER (MCP Servers - Execute Only Approved Actions)                  │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  Only if DelegationEnforcer approved:                                      │
│                                                                              │
│  ┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐       │
│  │  Zepto MCP       │   │  Blinkit MCP     │   │  BigBasket MCP   │       │
│  ├──────────────────┤   ├──────────────────┤   ├──────────────────┤       │
│  │ search_item()    │   │ search_item()    │   │ search_item()    │       │
│  │ add_to_cart()    │   │ add_to_cart()    │   │ add_to_cart()    │       │
│  │ checkout()       │   │ checkout()       │   │ checkout()       │       │
│  │ process_payment()│   │ process_payment()│   │ process_payment()│       │
│  └──────────────────┘   └──────────────────┘   └──────────────────┘       │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagrams

### Flow 1: Shopping Without Delegation

```
User Input: "Find best price for milk and bread"
    ↓
Agent (LangChain)
    ├─ Calls search_item("amul_milk_1l")
    └─ Calls compare_shopping_list("amul_milk_1l,britannia_bread")
    ↓
Price Comparison Engine
    ├─ Queries mock_mcp.zepto
    ├─ Queries mock_mcp.blinkit
    └─ Queries mock_mcp.bigbasket
    ↓
Result: {
    "items": [
        {"name": "Milk", "best_store": "blinkit", "price": 60},
        {"name": "Bread", "best_store": "bigbasket", "price": 40}
    ],
    "total_cost": 100,
    "stores_needed": ["blinkit", "bigbasket"]
}
    ↓
Agent responds with recommendation
```

### Flow 2: Shopping With Delegation (The Key Difference)

```
User A (Owner John): "Set delegation to Agent B"
    ├─ Rules: {
    │   "allowed_stores": ["zepto", "blinkit"],
    │   "allowed_categories": ["dairy", "bakery"],
    │   "max_total": 1000,
    │   "max_per_item": 300
    │ }
    └─ Stored in DelegationEnforcer
    ↓
User B (Delegate Agent): "Buy milk and bread"
    ↓
Agent (LangChain)
    ├─ Price Comparison → Get best prices
    ├─ Result → milk from Blinkit (60), bread from BigBasket (40)
    └─ Total → 100
    ↓
DelegationEnforcer.validate_action(
    owner="john@example.com",
    delegate="agent_assistant",
    action={
        "items": [
            {"name": "Milk", "price": 60, "category": "dairy"},
            {"name": "Bread", "price": 40, "category": "bakery"}
        ],
        "stores": ["blinkit", "bigbasket"],
        "total_cost": 100
    }
)
    ↓
Validation Checks:
    ├─ ✅ Stores in whitelist? (blinkit, bigbasket) → YES
    ├─ ✅ Categories allowed? (dairy, bakery) → YES
    ├─ ✅ Under budget? (100 < 1000) → YES
    ├─ ✅ Per-item limits? (60 < 300, 40 < 300) → YES
    └─ ✅ All checks pass → APPROVED
    ↓
Return: {
    "allowed": true,
    "reason": "Action is within delegation boundaries"
}
    ↓
MCP Execution: Process purchase through Blinkit & BigBasket
```

### Flow 3: Violation Scenario - Budget Exceeded

```
User B (Delegate Agent): "Buy expensive items"
    ↓
Agent tries to buy: Milk (60) + Bread (45) + Coffee (500) = 605
                                              (Wait... coffee not in allowed categories!)
    ↓
Actually tries: Milk (60) + Bread (45) + Rice (500) = 605
    ↓
DelegationEnforcer.validate_action()
    ├─ Check stores → ✅ Zepto allowed
    ├─ Check categories → ❌ Rice in "grains", not in allowed ["dairy", "bakery"]
    │
    │ VIOLATION DETECTED!
    │
    └─ Return: {
        "allowed": false,
        "reason": "Category 'grains' not in allowed categories: ['dairy', 'bakery']",
        "violation_type": "category_not_allowed",
        "item": "Rice"
    }
    ↓
Action BLOCKED
No MCP execution
Agent informed of violation
```

---

## Component Interactions

### Components and Their Relationships

```
┌────────────────────────────────────────────────────────────┐
│ LangChain Agent (langchain_agent.py)                       │
├────────────────────────────────────────────────────────────┤
│  Uses:                                                      │
│  - Ollama LLM                                               │
│  - Tools (tools.py)                                         │
│  - Prompts (prompts.py)                                     │
└───────┬──────────────────────────────────────────────────┬──┘
        │                                                    │
        ↓                                                    ↓
┌──────────────────────────┐                    ┌──────────────────────────┐
│ DecisionEngine           │                    │ DelegationEnforcer       │
│ (decision_engine.py)     │                    │ (delegation_enforcer.py) │
├──────────────────────────┤                    ├──────────────────────────┤
│ LLM-powered decisions    │                    │ ENFORCES RULES           │
│ - Strategy selection     │                    │ - Validates every action │
│ - Item categorization    │                    │ - Blocks violations      │
│ - Explanations           │                    │ - Logs decisions         │
└───────┬──────────────────┘                    └──────────────────────────┘
        │                                                    
        ↓                                                    
┌──────────────────────────┐                    
│ PriceComparisonEngine    │                    
│ (price_comparison.py)    │                    
├──────────────────────────┤                    
│ Business logic           │                    
│ - Finds best prices      │                    
│ - Compares lists         │                    
│ - Calculates savings     │                    
└───────┬──────────────────┘                    
        │                                       
        ↓                                       
┌──────────────────────────────────────────────────────────┐
│ MCP Servers (mock_mcp.py)                                │
├──────────────────────────────────────────────────────────┤
│ - Zepto (test catalog)                                   │
│ - Blinkit (test catalog)                                 │
│ - BigBasket (test catalog)                               │
└──────────────────────────────────────────────────────────┘
```

---

## Key Design Principles

### 1. Separation of Concerns
```
Reasoning (Can be flexible)
    ↓ Makes decisions
Enforcement (Must be strict)
    ↓ Validates decisions
Action (Execute only approved)
```

### 2. Defense in Depth
- Multiple validation checks
- Not relying on single rule
- Fail-secure (default: block)

### 3. Traceability
- Every decision logged
- Every validation checked
- Clear reason for blocks

### 4. User Control
- Owner defines rules
- Rules are specific
- Delegate cannot exceed authority

---

## Security Guarantees

```
┌─────────────────────────────────────────────────────────────┐
│ GUARANTEE 1: Reasoning ≠ Execution                          │
├─────────────────────────────────────────────────────────────┤
│ Agent can reason about buying anything                      │
│ But enforcement stops unauthorized actions                  │
│ Example: Agent wants to buy iPhone, enforcement blocks it   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ GUARANTEE 2: All Actions Through Enforcer                   │
├─────────────────────────────────────────────────────────────┤
│ No bypass possible - all routes go through DelegationEnforcer
│ MCP never executes without approval                          │
│ Direct API calls prevented by architecture                  │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ GUARANTEE 3: Clear Blocking                                 │
├─────────────────────────────────────────────────────────────┤
│ When rule violated: Action blocked immediately              │
│ Reason provided: Which rule, why, what values               │
│ No silent failures: Clear feedback                          │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ GUARANTEE 4: Traceability                                   │
├─────────────────────────────────────────────────────────────┤
│ Agent decision logged                                       │
│ Validation checks logged                                    │
│ Enforcement decision logged                                 │
│ Audit trail: decision → validation → action                │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ GUARANTEE 5: Scoped Delegation                              │
├─────────────────────────────────────────────────────────────┤
│ Budget-limited: Can't spend more than max_total             │
│ Store-limited: Can only shop at whitelisted stores          │
│ Category-limited: Can only buy approved item types          │
│ Price-limited: Can't buy items over per-item limit          │
│ Time-limited: Can only shop in allowed time window          │
│ Duration-limited: Delegation expires on set date            │
└─────────────────────────────────────────────────────────────┘
```

---

## Comparison: Without vs With Delegation

```
WITHOUT DELEGATION:
┌──────────────────────────────────────────────────────────┐
│ Agent asks: "What's the best price?"                     │
│ System responds: "Here are options"                      │
│ Agent decides: "I'll buy from Blinkit"                  │
│ System executes: No validation needed                   │
└──────────────────────────────────────────────────────────┘

WITH DELEGATION (This System):
┌──────────────────────────────────────────────────────────┐
│ Agent asks: "What's the best price?"                     │
│ System responds: "Here are options"                      │
│ Agent decides: "I'll buy from Blinkit"                  │
│ ⭐ System validates: "Are you allowed?"                  │
│   - Check rules...                                       │
│   - Check budget...                                      │
│   - Check stores...                                      │
│   - Check categories...                                  │
│ System either:                                           │
│   ✅ Executes: "Approved!"                              │
│   ❌ Blocks: "Not allowed because..."                   │
└──────────────────────────────────────────────────────────┘
```

---

**This architecture ensures agents are helpful AND safe!**
