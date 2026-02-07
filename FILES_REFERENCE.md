# 📋 PROJECT FILES REFERENCE

## Complete Grocery Agent System Files

### Core System Files

#### 1. `mock_mcp.py`
**Purpose**: Mock MCP servers for testing  
**What it does**:
- Simulates Zepto, Blinkit, BigBasket APIs
- Returns item data with prices and categories
- Used for testing without real store connections

#### 2. `price_comparison.py` ⭐
**Purpose**: Price comparison engine  
**Key Methods**:
- `find_best_price(item_key)` - Find cheapest store for item
- `compare_shopping_list(items)` - Compare multiple items
- `optimize_for_single_store(items)` - Best single-store option
**Why it matters**: Pure business logic, no policy enforcement

#### 3. `decision_engine.py`
**Purpose**: LLM-powered decision making  
**Key Methods**:
- `decide_shopping_strategy()` - Use LLM to decide strategy
- `check_item_category()` - Verify item is grocery (not electronics)
- `explain_decision()` - Generate user-friendly explanations
**Why it matters**: Reasoning layer, not security layer

#### 4. `delegation_enforcer.py` ⭐⭐⭐
**Purpose**: THE SECURITY BOUNDARY  
**Key Methods**:
- `add_delegation()` - Create delegation rules
- `validate_action()` - **The critical method** - Check every action
- `check_delegation_active()` - Verify delegation still valid
- `block_action()` - Log blocked actions
**Why it matters**: This is where policies are enforced

#### 5. `tools.py`
**Purpose**: LangChain tools for agent  
**Tools Created**:
- `search_item` - Find item price
- `compare_shopping_list` - Compare items
- `check_category` - Verify item type
- `check_delegation` - Check delegation rules
**Why it matters**: Interface between agent and business logic

#### 6. `prompts.py`
**Purpose**: LLM prompt templates  
**Contains**:
- `GROCERY_AGENT_SYSTEM_PROMPT` - Main agent instructions
- `DECISION_EXPLANATION_TEMPLATE` - How to explain decisions
- `DELEGATION_PROMPT_TEMPLATE` - How to evaluate delegations
- `POLICY_VIOLATION_TEMPLATE` - How to detect violations
**Why it matters**: Guides LLM behavior

#### 7. `langchain_agent.py`
**Purpose**: Main orchestration agent  
**Key Methods**:
- `__init__()` - Setup agent with tools
- `chat()` - Conversational interface
- `setup_delegation()` - Create delegation rules
- `shop()` - Execute shopping with delegation
**Why it matters**: Coordinates all components

### Demo & Documentation

#### 8. `demo_simple.py` ✅ **RUN THIS ONE**
**Purpose**: Working demo without Ollama  
**Shows**:
- ✅ DEMO 1: Price comparison
- ✅ DEMO 2: Delegation setup
- ✅ DEMO 3: Valid action approved
- ❌ DEMO 4: Budget violation blocked
- ❌ DEMO 5: Store violation blocked
- ❌ DEMO 6: Category violation blocked
**How to run**: `python agent/demo_simple.py`

#### 9. `demo.py`
**Purpose**: Full demo with LLM (requires Ollama)  
**Shows**: Same as demo_simple.py but with LLM reasoning  
**How to run**: `python agent/demo.py` (requires Ollama running)

#### 10. `README.md`
**Purpose**: Complete system documentation  
**Contains**:
- Quick start guide
- Architecture explanation
- Feature descriptions
- Integration guide
- Example delegation rules

#### 11. `SUBMISSION_GUIDE.md`
**Purpose**: Hackathon submission guide  
**Contains**:
- What you've built summary
- How to record video
- What judges will see
- Submission checklist
- Email template

#### 12. `__init__.py`
**Purpose**: Python package initialization  
**What it does**: Makes `agent/` a Python package

---

## 🎯 File Dependencies

```
langchain_agent.py
  ├── price_comparison.py
  ├── decision_engine.py
  ├── delegation_enforcer.py (⭐ SECURITY)
  ├── tools.py
  │   ├── price_comparison.py
  │   ├── decision_engine.py
  │   └── delegation_enforcer.py
  └── prompts.py

decision_engine.py
  └── langchain_community.llms (Ollama)

demo_simple.py
  ├── price_comparison.py
  ├── delegation_enforcer.py
  └── mock_mcp.py

demo.py
  ├── All of the above
  └── langchain_agent.py
```

---

## 🔒 Security Boundary

```
┌─────────────────────────┐
│  LangChain Agent        │ ← Can reason freely
│  (Thinks & Plans)       │
└────────┬────────────────┘
         │ "I want to buy X"
         ↓
┌─────────────────────────┐
│ DelegationEnforcer      │ ← ⭐ SECURITY WALL
│ (Validates & Enforces)  │
│ validate_action()       │
└────────┬────────────────┘
         │ "Approved" or "Blocked"
         ↓
┌─────────────────────────┐
│  MCP Servers            │ ← Execute only approved
│  (Real-World Actions)   │
└─────────────────────────┘
```

---

## 📊 How Files Work Together

### Flow 1: Basic Shopping (No Delegation)
```
User: "Find best price for milk"
  ↓
Agent (LangChain) - Asks tools
  ↓
price_comparison.py - Finds best prices
  ↓
mock_mcp.py - Returns store data
  ↓
Agent responds with comparison
```

### Flow 2: Shopping with Delegation
```
User (John): Sets delegation rules
  ↓
delegation_enforcer.py - Stores rules
  ↓
Agent (Assistant): "I want to buy milk"
  ↓
delegation_enforcer.validate_action() - Checks rules
  ├─ ✅ All rules pass → Approved
  └─ ❌ Rule violated → Blocked
  ↓
MCP (if approved) - Execute purchase
```

---

## 🚀 Quick Reference

| File | Purpose | Security Role | When to Run |
|------|---------|---|---|
| `mock_mcp.py` | Test data | None | For all tests |
| `price_comparison.py` | Price logic | None | Business logic |
| `decision_engine.py` | LLM reasoning | Partial | Decision making |
| `delegation_enforcer.py` | Rule enforcement | **MAIN** | **Every action** |
| `tools.py` | Agent tools | None | Agent setup |
| `prompts.py` | LLM templates | None | LLM initialization |
| `langchain_agent.py` | Orchestration | None | Agent creation |
| `demo_simple.py` | Verification | All | **Run to test** |

---

## ✅ Testing Checklist

Run this to verify everything works:

```bash
# 1. Test price comparison
python agent/price_comparison.py

# 2. Test decision engine
python agent/decision_engine.py

# 3. Test delegation enforcer
python agent/delegation_enforcer.py

# 4. Run complete demo
python agent/demo_simple.py

# 5. Expected output: All demos pass with violations blocked
```

---

## 📝 File Statistics

| File | Lines | Purpose |
|------|-------|---------|
| `mock_mcp.py` | ~20 | Mock data |
| `price_comparison.py` | ~70 | Price logic |
| `decision_engine.py` | ~80 | LLM decisions |
| `delegation_enforcer.py` | ~150 | ⭐ **Security** |
| `tools.py` | ~60 | Agent tools |
| `prompts.py` | ~60 | Prompts |
| `langchain_agent.py` | ~80 | Orchestration |
| **Total** | **~500** | **Complete System** |

---

## 🎯 Most Important Files for Judges

1. **`delegation_enforcer.py`** - Shows how you enforce rules
2. **`demo_simple.py`** - Shows violations being blocked
3. **`README.md`** - Explains architecture
4. **`langchain_agent.py`** - Shows full integration

---

## 🔐 What Makes This System Secure

1. **Separation of Concerns**
   - Reasoning (decision_engine.py) ≠ Enforcement (delegation_enforcer.py)
   - Agent can think freely
   - But enforcement is strict

2. **Multiple Validation Points**
   - Store whitelist validation
   - Category validation
   - Budget validation
   - Per-item price validation
   - Time window validation

3. **Clear Blocking**
   - Every violation is caught
   - Clear reason provided
   - No action executes if any rule fails

4. **Traceability**
   - Every decision logged
   - Every validation checked
   - Clear audit trail

---

**This system is ready for the ArmorIQ Hackathon! 🚀**
