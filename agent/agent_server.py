"""
Agent HTTP Server — Flask-based REST API for the Grocery Shopping Agent
=======================================================================
Exposes the LangChain agent as an HTTP API that can be registered on
the ArmorIQ platform (platform.armoriq.ai).

Usage:
    python agent_server.py

Endpoints:
    GET  /                  → Agent info
    GET  /health            → Health check
    POST /chat              → Send a message to the agent
    POST /shop              → Run shopping pipeline
    POST /compare           → Compare prices
    GET  /stores            → List available stores
    GET  /categories        → List available categories
    GET  /items             → List all items
"""

import os
import sys
import json
from flask import Flask, jsonify, request
from functools import wraps

from mock_mcp import MockMCP
from mock_data import get_all_catalogs, list_all_items, list_items_by_category
from price_comparison import PriceComparisonEngine
from decision_engine import DecisionEngine
from delegation_enforcer import DelegationEnforcer, DelegationRule

app = Flask(__name__)

# API Key for ArmorIQ authentication
API_KEY = os.environ.get("AGENT_API_KEY", "armoriq-grocery-2026")

# ─── Global state ────────────────────────────────────────────
mcp_servers = {}
price_engine = None
decision_engine = None
ALL_ITEM_KEYS = []

AVAILABLE_STORES = ["zepto", "blinkit", "bigbasket"]
AVAILABLE_CATEGORIES = [
    "dairy", "bakery", "oils", "grains", "beverages",
    "spices", "vegetables", "fruits", "snacks", "electronics",
]


def setup():
    global mcp_servers, price_engine, decision_engine, ALL_ITEM_KEYS

    catalogs = get_all_catalogs()
    mcp_servers = {name: MockMCP(cat) for name, cat in catalogs.items()}
    price_engine = PriceComparisonEngine(mcp_servers)
    ALL_ITEM_KEYS = list_all_items()

    try:
        from langchain_community.llms import Ollama
        llm = Ollama(model="qwen3:4b", temperature=0.1)
        decision_engine = DecisionEngine(llm)
        print("✅ LLM + DecisionEngine ready")
    except Exception as e:
        print(f"⚠️  LLM not available: {e}")
        decision_engine = None

    print(f"📦 {len(ALL_ITEM_KEYS)} items loaded across {len(mcp_servers)} stores")


# ─── API Key middleware ──────────────────────────────────────
def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        key = (
            request.headers.get("X-API-Key")
            or request.headers.get("Authorization", "").replace("Bearer ", "")
            or request.args.get("api_key", "")
        )
        if key != API_KEY:
            return jsonify({"error": "Invalid or missing API key"}), 401
        return f(*args, **kwargs)
    return decorated


# ─── Routes ──────────────────────────────────────────────────
@app.route("/")
def index():
    return jsonify({
        "agent": "Grocery Shopping Assistant",
        "version": "1.0.0",
        "model": "qwen3:4b (Ollama)",
        "framework": "LangChain ReAct Agent",
        "stores": AVAILABLE_STORES,
        "categories": AVAILABLE_CATEGORIES,
        "total_items": len(ALL_ITEM_KEYS),
        "capabilities": [
            "price_comparison", "smart_shopping", "delegation_enforcement",
            "multi_store_optimization", "category_filtering",
        ],
        "endpoints": [
            "GET  /health",
            "POST /chat",
            "POST /shop",
            "POST /compare",
            "GET  /stores",
            "GET  /categories",
            "GET  /items",
        ],
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "agent": "Grocery Shopping Assistant",
        "llm_available": decision_engine is not None,
        "stores_connected": len(mcp_servers),
        "items_loaded": len(ALL_ITEM_KEYS),
    })


@app.route("/stores")
def stores():
    return jsonify({"stores": AVAILABLE_STORES})


@app.route("/categories")
def categories():
    return jsonify({"categories": AVAILABLE_CATEGORIES})


@app.route("/items")
def items():
    return jsonify({"count": len(ALL_ITEM_KEYS), "items": ALL_ITEM_KEYS})


@app.route("/compare", methods=["POST"])
@require_api_key
def compare():
    body = request.get_json(silent=True) or {}
    item_keys = body.get("items", [])
    if not item_keys:
        return jsonify({"error": "items list is required"}), 400

    comparison = price_engine.compare_shopping_list(item_keys)
    return jsonify(comparison)


@app.route("/shop", methods=["POST"])
@require_api_key
def shop():
    body = request.get_json(silent=True) or {}
    item_keys = body.get("items", [])
    budget = body.get("budget", float("inf"))
    max_per_item = body.get("max_per_item", float("inf"))
    allowed_stores = body.get("allowed_stores", AVAILABLE_STORES)
    allowed_categories = body.get("allowed_categories", AVAILABLE_CATEGORIES)
    owner = body.get("owner", "Owner")
    delegate = body.get("delegate", "Agent")

    if not item_keys:
        return jsonify({"error": "items list is required"}), 400

    # 1. Price comparison
    comparison = price_engine.compare_shopping_list(item_keys)

    # 2. Decision engine
    strategy = None
    if decision_engine:
        try:
            strategy = decision_engine.decide_shopping_strategy(
                comparison, user_preferences={"prefer": "savings"}
            )
        except Exception:
            strategy = {"recommendation": "Multi-store for best savings"}

    # 3. Delegation enforcement
    rule = DelegationRule(
        owner=owner, delegate=delegate,
        allowed_stores=allowed_stores,
        allowed_categories=allowed_categories,
        max_total_budget=budget,
        max_per_item=max_per_item,
        time_window_hours=24,
    )
    enforcer = DelegationEnforcer([rule])

    results = []
    all_ok = True
    for item in comparison["items"]:
        store = item["best_store"]
        price = item["best_price"]
        # Get category
        cat = "unknown"
        for sname, mcp in mcp_servers.items():
            d = mcp.search_item(item["item_key"])
            if d:
                cat = d.get("category", "unknown")
                break

        store_ok = store in allowed_stores
        price_ok = price <= max_per_item
        cat_ok = cat in allowed_categories

        passed = store_ok and price_ok and cat_ok
        if not passed:
            all_ok = False

        reasons = []
        if not store_ok: reasons.append(f"store '{store}' blocked")
        if not cat_ok: reasons.append(f"category '{cat}' blocked")
        if not price_ok: reasons.append(f"price ₹{price} > max ₹{max_per_item}")

        results.append({
            "item_key": item["item_key"],
            "item_name": item["item_name"],
            "best_store": store,
            "best_price": price,
            "category": cat,
            "allowed": passed,
            "violations": reasons,
        })

    budget_ok = comparison["total_cost"] <= budget
    if not budget_ok:
        all_ok = False

    # 4. Execute if all passed
    executed = []
    if all_ok:
        for item in comparison["items"]:
            store = item["best_store"]
            if store in mcp_servers:
                res = mcp_servers[store].add_to_cart(item["item_key"], 1)
                executed.append(res)

    return jsonify({
        "order_placed": all_ok,
        "comparison": comparison,
        "strategy": strategy,
        "delegation_check": {
            "owner": owner,
            "delegate": delegate,
            "allowed_stores": allowed_stores,
            "allowed_categories": allowed_categories,
            "budget": budget,
            "max_per_item": max_per_item,
            "budget_ok": budget_ok,
            "all_items_ok": all_ok,
            "items": results,
        },
        "execution": executed if all_ok else "BLOCKED by delegation enforcer",
    })


@app.route("/chat", methods=["POST"])
@require_api_key
def chat():
    body = request.get_json(silent=True) or {}
    message = body.get("message", "")
    if not message:
        return jsonify({"error": "message is required"}), 400

    return jsonify({
        "agent": "Grocery Shopping Assistant",
        "message": message,
        "response": (
            "Use POST /shop with {items, budget, allowed_stores, allowed_categories} "
            "for shopping, or POST /compare with {items} for price comparison."
        ),
        "available_actions": ["shop", "compare", "list_category"],
    })


# ─── Main ────────────────────────────────────────────────────
if __name__ == "__main__":
    setup()
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"\n🤖 Agent Server running on http://localhost:{port}")
    print(f"   API Key: {API_KEY}\n")
    app.run(host="0.0.0.0", port=port, debug=False)
