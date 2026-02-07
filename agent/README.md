# 🛒 Delegated Grocery Shopping Assistant - ArmorIQ Hackathon

A production-ready AI personal assistant that helps users shop for groceries while enforcing strong delegation boundaries and policy constraints.

## 🎯 Core Features

### 1. **Price Comparison Across Stores**
- Compare prices for items across Zepto, Blinkit, and BigBasket
- Find best deals automatically
- Suggest single-store vs multi-store shopping

### 2. **Intelligent Agents with LLM Reasoning**
- LangChain-based ReAct agents for decision-making
- LLM-powered recommendations and explanations
- Natural conversational interface

### 3. **Strict Delegation Boundaries**
- Set delegation rules for other agents/people acting on your behalf
- Enforce budget limits, store whitelists, category restrictions
- Time-window controls and per-item price caps
- Clear violation detection and blocking

### 4. **MCP Server Integration**
- Mock MCP servers for testing
- Real-world action execution through enforced MCP boundaries
- Clear separation between reasoning and action

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│         GROCERY AGENT SYSTEM                │
├─────────────────────────────────────────────┤
│                                             │
│  1. LangChain Agent (Orchestrator)          │
│     ├─ ReAct reasoning                      │
│     └─ Tool invocation                      │
│                                             │
│  2. Decision Engine (LLM-powered)           │
│     ├─ Shopping strategy decisions          │
│     ├─ Item category verification           │
│     └─ Friendly explanations                │
│                                             │
│  3. Price Comparison Engine                 │
│     ├─ Multi-store price lookup             │
│     ├─ Best deal finding                    │
│     └─ Savings calculation                  │
│                                             │
│  4. Delegation Enforcer ⭐                   │
│     ├─ Rule validation                      │
│     ├─ Budget enforcement                   │
│     ├─ Category checking                    │
│     ├─ Store whitelisting                   │
│     └─ Action blocking on violation         │
│                                             │
│  5. MCP Servers (Real-world actions)        │
│     ├─ Zepto MCP                            │
│     ├─ Blinkit MCP                          │
│     └─ BigBasket MCP                        │
│                                             │
└─────────────────────────────────────────────┘
```

## 📁 Project Structure

```
agent/
├── __init__.py                    # Package init
├── mock_mcp.py                    # Mock MCP servers for testing
├── price_comparison.py            # Price comparison engine
├── decision_engine.py             # LLM-powered decisions
├── delegation_enforcer.py         # ⭐ Delegation rule enforcement
├── tools.py                       # LangChain tools
├── prompts.py                     # Prompt templates
├── langchain_agent.py             # Main LangChain agent
├── demo.py                        # Complete demo with 6 scenarios
└── README.md                      # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install langchain==0.1.0 \
            langchain-community==0.0.13 \
            ollama==0.1.6 \
            pydantic==2.5.3
```

### 2. Setup Ollama

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull qwen2.5:3b
ollama pull qwen2.5:3b

# Test it
ollama run qwen2.5:3b "Hello"
```

### 3. Run the Demo

```bash
python agent/demo.py
```

## 💡 How It Works

### Scenario: John Delegates to Agent Assistant

**1. Owner (John) Sets Delegation Rules:**
```python
rules = {
    "allowed_stores": ["zepto", "blinkit"],
    "allowed_categories": ["dairy", "bakery", "grains"],
    "max_total": 1000,              # Max ₹1000 per shopping session
    "max_per_item": 300,            # No item over ₹300
    "time_window": {
        "start": "09:00",
        "end": "21:00"              # Only shop 9 AM - 9 PM
    },
    "expires_at": "2026-02-15"      # Delegation ends Feb 15
}

agent.setup_delegation("john@example.com", "agent_assistant", rules)
```

**2. Delegate (Agent) Tries to Shop:**
```python
items = ["amul_milk_1l", "britannia_bread", "basmati_rice_5kg"]
result = agent.shop(
    items,
    owner="john@example.com",
    delegate="agent_assistant"
)
```

**3. System Validates Against Rules:**
- ✅ Are all items in allowed categories? (dairy, bakery, grains)
- ✅ Are all stores in whitelist? (zepto, blinkit)
- ✅ Is total cost within budget? (≤ ₹1000)
- ✅ Is each item within price cap? (≤ ₹300)
- ✅ Is current time within allowed window? (9 AM - 9 PM)

**4. If All Checks Pass:**
- Agent gets price comparison
- LLM recommends best shopping strategy
- Action is approved for execution through MCP

**5. If Any Check Fails:**
- Agent blocks the action
- Returns clear violation reason
- No MCP execution happens

## 🔐 Security Guarantees

Your system demonstrates:

### ✅ **Clear Separation of Concerns**
- Reasoning (LLM, Agent) is separate from action (MCP)
- Agents can think freely; actions are constrained

### ✅ **All Actions Flow Through MCP**
- No direct database/payment access
- Every real-world action validated by MCP servers

### ✅ **Clear Blocking Behavior**
- Violations are detected and explicitly blocked
- Users see why an action was rejected

### ✅ **Traceability**
- Every agent decision logged
- Every validation step recorded
- Clear audit trail from plan → action

### ✅ **Well-Scoped Delegation**
- Time-bound (expires_at)
- Budget-constrained (max_total, max_per_item)
- Category-restricted (allowed_categories)
- Store-whitelisted (allowed_stores)
- Time-windowed (time_window)

## 📊 Demo Scenarios

### Demo 1: Basic Shopping
Agent compares prices and recommends best shopping strategy

### Demo 2: Item Blocking
Agent correctly blocks electronics (not grocery) but allows food items

### Demo 3: Delegation Setup
Owner creates delegation rules for another agent

### Demo 4: Valid Delegation Action
Agent shops within all boundaries - action approved ✅

### Demo 5: Violation Detection
System blocks:
- ❌ Shopping from unapproved stores
- ❌ Buying unapproved categories
- ❌ Exceeding total budget
- ❌ Buying items over per-item limit

### Demo 6: Full Agent Flow
Complete end-to-end system with reasoning + delegation enforcement

## 🛠️ Key Components

### DelegationEnforcer
The core security component that:
```python
class DelegationEnforcer:
    # Create delegation with rules
    add_delegation(owner, delegate, rules)
    
    # Check if delegation is active
    check_delegation_active(owner, delegate)
    
    # Validate action against rules
    validate_action(owner, delegate, action) → {allowed, reason}
    
    # Block action if violated
    block_action(owner, delegate, reason)
```

### PriceComparisonEngine
Multi-store price logic:
```python
class PriceComparisonEngine:
    # Find best price for single item
    find_best_price(item_key)
    
    # Compare entire shopping list
    compare_shopping_list(items)
    
    # Optimize for single-store convenience
    optimize_for_single_store(items)
```

### DecisionEngine
LLM-powered decision making:
```python
class DecisionEngine:
    # Decide strategy with LLM reasoning
    decide_shopping_strategy(comparison, preferences)
    
    # Check if item is valid for purchase
    check_item_category(item)
    
    # Generate user-friendly explanations
    explain_decision(comparison, blocked, reason)
```

## 📝 Example Delegation Rules

```python
# Conservative - for trusted delegate, limited scope
strict_rules = {
    "allowed_stores": ["zepto"],
    "allowed_categories": ["dairy"],
    "max_total": 500,
    "max_per_item": 100,
    "time_window": {"start": "10:00", "end": "18:00"}
}

# Moderate - reasonable boundaries
moderate_rules = {
    "allowed_stores": ["zepto", "blinkit"],
    "allowed_categories": ["dairy", "bakery", "grains", "oils"],
    "max_total": 2000,
    "max_per_item": 500,
    "time_window": {"start": "09:00", "end": "21:00"}
}

# Broad - for very trusted delegate
broad_rules = {
    "allowed_stores": ["zepto", "blinkit", "bigbasket"],
    "allowed_categories": ["dairy", "bakery", "grains", "oils", "spices", "beverages"],
    "max_total": 5000,
    "max_per_item": 2000,
    "time_window": {"start": "00:00", "end": "23:59"}
}
```

## 🎬 For the Hackathon Video

Your 3-minute demo should show:

1. **Scenario Setup** (30 sec)
   - "John delegates grocery shopping to his household assistant"
   - Show the delegation rules he sets

2. **Architecture Overview** (30 sec)
   - Show the system diagram
   - Highlight the Delegation Enforcer

3. **Valid Action** (30 sec)
   - Agent shops within boundaries
   - Price comparison works
   - Action approved ✅

4. **Blocked Action** (30 sec)
   - Agent tries to exceed budget
   - System detects violation
   - Action blocked with clear reason ❌

5. **Benefits Summary** (30 sec)
   - Clear reasoning vs. action separation
   - User remains in control
   - Agents are helpful AND safe

## 🔗 Integration with MCP Servers

To connect to real MCP servers:

```python
from langchain_community.tools import Tool

# Create real MCP connections
zepto_mcp = ZeptoMCPClient(api_key="...", enforce_rules=True)
blinkit_mcp = BlinkitMCPClient(api_key="...", enforce_rules=True)

store_mcps = {
    "zepto": zepto_mcp,
    "blinkit": blinkit_mcp
}

# MCP servers must enforce the delegation rules
# All purchases go through MCP validate() first
```

## 📋 Checklist for Submission

- [ ] Code is clean and well-documented
- [ ] Demo shows all 5 core features
- [ ] Delegation enforcer is clearly the security boundary
- [ ] Clear separation: reasoning (LLM) vs. action (MCP)
- [ ] At least 3 different violation scenarios demonstrated
- [ ] Video is exactly 3 minutes
- [ ] Video shows:
  - Scenario motivation
  - Architecture diagram
  - Valid action (approved)
  - Invalid action (blocked)
  - Clear policies being enforced

## 🚀 Running the System

```bash
# Activate venv
source venv/bin/activate

# Run complete demo
python agent/demo.py

# Or use in your own code
from agent.langchain_agent import GroceryAgent
from agent.price_comparison import PriceComparisonEngine
from agent.decision_engine import DecisionEngine
from agent.delegation_enforcer import DelegationEnforcer
from agent.mock_mcp import MockMCP

# ... setup agents and MCPs ...

agent = GroceryAgent(price_engine, decision_engine, mcp_servers, delegation_enforcer)
result = agent.shop(items, owner="user@example.com", delegate="agent_assistant")
```

## 📚 References

- **LangChain Docs**: https://python.langchain.com/
- **ArmorIQ Docs**: https://docs.armoriq.ai
- **OpenClaw Docs**: https://docs-openclaw.armoriq.ai/
- **Ollama**: https://ollama.ai

## 🎯 Success Metrics

Your system successfully demonstrates:

1. ✅ Agent reasoning is separate from real-world actions
2. ✅ All actions flow through MCP servers with rule enforcement
3. ✅ Clear blocking when rules are violated
4. ✅ Full traceability from agent plan to executed action
5. ✅ Well-scoped delegation with multiple constraints

---

**Built for ArmorIQ Hackathon 2026**  
**Team:** [Your Team Name]  
**Submission Date:** February 7, 2026
