"""
MCP HTTP Server — Flask-based REST API for each grocery store
=============================================================
Exposes store data as an HTTP API that can be registered on
the ArmorIQ platform (platform.armoriq.ai).

Usage:
    python mcp_server.py zepto   8001
    python mcp_server.py blinkit 8002
    python mcp_server.py bigbasket 8003

Endpoints:
    GET  /                  → Server info
    GET  /health            → Health check
    GET  /items             → List all items  (?category=dairy)
    GET  /items/<key>       → Item details
    GET  /price/<key>       → Price lookup
    GET  /search?q=milk     → Search items by name
    GET  /categories        → List categories
    POST /cart/add          → Add item to cart
    POST /cart/checkout     → Checkout cart
"""

import sys
import json
import os
from functools import wraps
from flask import Flask, jsonify, request

from mock_data import get_catalog

# ─── Globals ─────────────────────────────────────────────────
app = Flask(__name__)
STORE_NAME = ""
CATALOG = {}
CART = []  # in-memory cart for demo

# API Key for ArmorIQ authentication
API_KEY = os.environ.get("MCP_API_KEY", "armoriq-grocery-2026")


# ─── API Key middleware ──────────────────────────────────────
def require_api_key(f):
    """Decorator to require API key on protected routes."""
    @wraps(f)
    def decorated(*args, **kwargs):
        key = request.headers.get("X-API-Key") or request.headers.get("Authorization", "").replace("Bearer ", "")
        if not key:
            # Also check query param for easy testing
            key = request.args.get("api_key", "")
        if key != API_KEY:
            return jsonify({"error": "Invalid or missing API key", "store": STORE_NAME}), 401
        return f(*args, **kwargs)
    return decorated


# ─── Routes ──────────────────────────────────────────────────
@app.route("/")
def index():
    return jsonify({
        "server": f"{STORE_NAME.title()} Grocery MCP",
        "store": STORE_NAME,
        "protocol": "MCP over HTTP",
        "version": "1.0.0",
        "total_items": len(CATALOG),
        "endpoints": [
            "GET  /health",
            "GET  /items",
            "GET  /items/<key>",
            "GET  /price/<key>",
            "GET  /search?q=<query>",
            "GET  /categories",
            "POST /cart/add",
            "POST /cart/checkout",
        ],
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "store": STORE_NAME,
        "items_loaded": len(CATALOG),
    })


@app.route("/items")
@require_api_key
def list_items():
    category = request.args.get("category")
    items = {}
    for key, data in CATALOG.items():
        if category and data["category"] != category:
            continue
        items[key] = data
    return jsonify({
        "store": STORE_NAME,
        "count": len(items),
        "filter": {"category": category} if category else None,
        "items": items,
    })


@app.route("/items/<key>")
@require_api_key
def get_item(key):
    item = CATALOG.get(key)
    if not item:
        return jsonify({"error": f"Item '{key}' not found", "store": STORE_NAME}), 404
    return jsonify({"store": STORE_NAME, "item_key": key, **item})


@app.route("/price/<key>")
@require_api_key
def get_price(key):
    item = CATALOG.get(key)
    if not item:
        return jsonify({"error": f"Item '{key}' not found", "store": STORE_NAME}), 404
    return jsonify({
        "store": STORE_NAME,
        "item_key": key,
        "name": item["name"],
        "price": item["price"],
        "category": item["category"],
    })


@app.route("/search")
@require_api_key
def search():
    q = request.args.get("q", "").lower()
    if not q:
        return jsonify({"error": "Query parameter 'q' is required"}), 400
    results = {}
    for key, data in CATALOG.items():
        if q in key.lower() or q in data["name"].lower():
            results[key] = data
    return jsonify({
        "store": STORE_NAME,
        "query": q,
        "count": len(results),
        "results": results,
    })


@app.route("/categories")
@require_api_key
def categories():
    cats = {}
    for key, data in CATALOG.items():
        cat = data["category"]
        if cat not in cats:
            cats[cat] = {"count": 0, "items": []}
        cats[cat]["count"] += 1
        cats[cat]["items"].append(key)
    return jsonify({
        "store": STORE_NAME,
        "categories": cats,
    })


@app.route("/cart/add", methods=["POST"])
@require_api_key
def cart_add():
    body = request.get_json(silent=True) or {}
    item_key = body.get("item_key")
    qty = body.get("qty", 1)
    if not item_key:
        return jsonify({"error": "item_key is required"}), 400
    item = CATALOG.get(item_key)
    if not item:
        return jsonify({"error": f"Item '{item_key}' not found", "store": STORE_NAME}), 404
    entry = {
        "item_key": item_key,
        "name": item["name"],
        "price": item["price"],
        "category": item["category"],
        "qty": qty,
        "subtotal": item["price"] * qty,
    }
    CART.append(entry)
    return jsonify({
        "success": True,
        "store": STORE_NAME,
        "added": entry,
        "cart_size": len(CART),
        "cart_total": sum(c["subtotal"] for c in CART),
    })


@app.route("/cart/checkout", methods=["POST"])
@require_api_key
def cart_checkout():
    if not CART:
        return jsonify({"error": "Cart is empty", "store": STORE_NAME}), 400
    total = sum(c["subtotal"] for c in CART)
    order = {
        "store": STORE_NAME,
        "order_id": f"{STORE_NAME}-{len(CART):04d}",
        "items": list(CART),
        "total": total,
        "status": "confirmed",
        "message": f"Order placed on {STORE_NAME.title()}! Total: ₹{total}",
    }
    CART.clear()
    return jsonify(order)


# ─── Main ────────────────────────────────────────────────────
def main():
    global STORE_NAME, CATALOG

    if len(sys.argv) < 3:
        print("Usage: python mcp_server.py <store_name> <port>")
        print("  e.g. python mcp_server.py zepto 8001")
        sys.exit(1)

    STORE_NAME = sys.argv[1].lower()
    port = int(sys.argv[2])

    CATALOG = get_catalog(STORE_NAME)
    if not CATALOG:
        print(f"❌ Unknown store: {STORE_NAME}")
        print("   Valid stores: zepto, blinkit, bigbasket")
        sys.exit(1)

    print(f"🚀 {STORE_NAME.title()} MCP Server")
    print(f"   Items: {len(CATALOG)}")
    print(f"   URL:   http://localhost:{port}")
    print(f"   MCP URI: mcp://{STORE_NAME}-grocery")
    print()

    app.run(host="0.0.0.0", port=port, debug=False)


if __name__ == "__main__":
    main()
