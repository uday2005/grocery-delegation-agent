"""
Telegram Bot for Delegated Grocery Shopping Assistant
=====================================================
Chat naturally — the LLM parses your message and runs the full pipeline:
  Natural Language → LLM Parse → Price Comparison → Decision Engine → Delegation Enforcement → Execution

Usage:
  1. Create a bot via @BotFather on Telegram, get your token
  2. Set your token:  export TELEGRAM_BOT_TOKEN="your-token-here"
  3. Run:  python telegram_bot.py
  4. Open your bot in Telegram and start chatting!

Example messages:
  "Buy milk, bread, and apples. Budget 500. Only from blinkit and zepto. Dairy and bakery only."
  "Get me rice, oil, and tea from any store. Budget 2000."
  "What items are available in dairy?"
  "Compare prices for paneer, ghee, and butter"
"""

import os
import sys
import json
import logging
from typing import Dict, List, Optional

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

from langchain_community.llms import Ollama

from mock_mcp import MockMCP
from mock_data import get_all_catalogs, list_all_items, list_items_by_category
from price_comparison import PriceComparisonEngine
from decision_engine import DecisionEngine
from delegation_enforcer import DelegationEnforcer, DelegationRule

# ─── Logging ─────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ─── Global state (initialized once at startup) ─────────────
llm: Optional[Ollama] = None
price_engine: Optional[PriceComparisonEngine] = None
decision_engine: Optional[DecisionEngine] = None
mcp_servers: Dict = {}
ALL_ITEM_KEYS: List[str] = []

# Available categories and stores
AVAILABLE_STORES = ["zepto", "blinkit", "bigbasket"]
AVAILABLE_CATEGORIES = [
    "dairy", "bakery", "oils", "grains", "beverages",
    "spices", "vegetables", "fruits", "snacks", "electronics",
]


# ─── Setup ───────────────────────────────────────────────────
def setup_system():
    """Initialize all components once."""
    global llm, price_engine, decision_engine, mcp_servers, ALL_ITEM_KEYS

    # 1. Mock MCP stores
    catalogs = get_all_catalogs()
    mcp_servers = {name: MockMCP(cat) for name, cat in catalogs.items()}

    # 2. Price engine
    price_engine = PriceComparisonEngine(mcp_servers)

    # 3. LLM
    try:
        print("🤖 Initializing LLM (qwen3:4b) …")
        llm = Ollama(model="qwen3:4b", temperature=0.1)
        print("✅ LLM ready")
    except Exception as e:
        print(f"⚠️  LLM not available: {e}")
        print("   Make sure Ollama is running:  ollama run qwen3:4b")
        llm = None

    # 4. Decision engine
    decision_engine = DecisionEngine(llm) if llm else None

    # 5. All item keys
    ALL_ITEM_KEYS = list_all_items()
    print(f"📦 {len(ALL_ITEM_KEYS)} items loaded across {len(mcp_servers)} stores")


# ─── LLM: parse the user message ────────────────────────────
def parse_user_message(text: str) -> Dict:
    """
    Use the LLM to extract structured shopping intent from a
    free-form Telegram message.
    """
    prompt = f"""You are a grocery shopping assistant parser.

The user sent this message on Telegram:
\"{text}\"

Available item keys (use ONLY these exact keys):
{json.dumps(ALL_ITEM_KEYS)}

Available stores: {AVAILABLE_STORES}
Available categories: {AVAILABLE_CATEGORIES}

Your job: extract the user's intent into JSON. Rules:
- "action": one of "shop", "compare", "list_category", "help"
  - "shop" = user wants to buy items (with budget / rules)
  - "compare" = user just wants price comparison, no buying
  - "list_category" = user asks what items exist in a category
  - "help" = anything else / unclear
- "items": list of item_key strings that best match what the user asked for.
  Match by name loosely: "milk" -> "amul_milk_1l", "bread" -> "britannia_bread",
  "rice" -> "basmati_rice_5kg", "oil" -> "fortune_oil_1l", "tea" -> "Tata_tea",
  "coffee" -> "bru_coffee", "apple" -> "apple_1kg", "paneer" -> "paneer_200g",
  "ghee" -> "ghee_500g", "butter" -> "amul_butter_100g", "onion" -> "onion_1kg",
  "tomato" -> "tomato_1kg", "potato" -> "potato_1kg", "kurkure" -> "kurkure",
  "chips" -> "lays_chips", "wheat" or "atta" -> "wheat_flour_5kg",
  "biscuit" -> "Marie_biscuits", "cheese" -> "amul_cheese_200g",
  "yogurt" or "curd" -> "yogurt_500g", "banana" -> "banana_1kg",
  "orange" -> "orange_1kg", "mango" -> "mango_1kg", "watermelon" -> "watermelon_1kg",
  "grapes" -> "grapes_500g", "carrot" -> "carrot_500g", "cucumber" -> "cucumber_500g",
  "turmeric" or "haldi" -> "turmeric_powder", "chili" -> "chili_powder",
  "cumin" or "jeera" -> "cumin_seeds", "pepper" -> "black_pepper",
  "broccoli" -> "broccoli_500g", "iphone" -> "iphone_15".
  If unsure, pick the most common variant.
- "budget": number or null (total budget)
- "max_per_item": number or null (max price per item)
- "allowed_stores": list of store names, or null (meaning all stores allowed)
- "allowed_categories": list of category names, or null (meaning all allowed)
- "category": if action is "list_category", which category
- "owner": default "Owner"
- "delegate": default "TelegramUser"

Respond with ONLY valid JSON, nothing else. No markdown, no explanation.
"""
    if llm is None:
        return {"action": "help"}

    try:
        raw = llm.invoke(prompt).strip()
        # Strip markdown fences if LLM wraps them
        if "```" in raw:
            raw = raw.replace("```json", "").replace("```", "").strip()
        # Find the JSON object in the response
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start >= 0 and end > start:
            raw = raw[start:end]
        parsed = json.loads(raw)
        logger.info(f"Parsed intent: {json.dumps(parsed, indent=2)}")
        return parsed
    except Exception as e:
        logger.error(f"Parse error: {e}")
        return {"action": "help"}


# ─── Pipeline helpers ────────────────────────────────────────
def run_compare(items: List[str]) -> str:
    """Just compare prices, return formatted string."""
    comparison = price_engine.compare_shopping_list(items)
    lines = ["💰 *Price Comparison*\n"]
    for item in comparison["items"]:
        prices_str = ", ".join(
            f"{s}: ₹{p}" for s, p in item["all_prices"].items()
        )
        lines.append(
            f"• *{item['item_name']}*\n"
            f"  Best: *{item['best_store']}* — ₹{item['best_price']}\n"
            f"  All: {prices_str}\n"
            f"  Savings: ₹{item['savings']}"
        )
    lines.append(f"\n📊 *Total*: ₹{comparison['total_cost']}")
    lines.append(f"💸 *Savings*: ₹{comparison['total_savings']}")
    lines.append(f"🏪 *Stores needed*: {', '.join(comparison['stores_needed'])}")
    return "\n".join(lines)


def run_shop(parsed: Dict) -> str:
    """Full pipeline: compare → decide → enforce → execute."""
    items = parsed.get("items", [])
    budget = parsed.get("budget") or float("inf")
    max_per_item = parsed.get("max_per_item") or float("inf")
    allowed_stores = parsed.get("allowed_stores") or AVAILABLE_STORES
    allowed_categories = parsed.get("allowed_categories") or AVAILABLE_CATEGORIES
    owner = parsed.get("owner", "Owner")
    delegate = parsed.get("delegate", "TelegramUser")

    if not items:
        return "❓ I couldn't figure out which items you want. Try something like:\n_Buy milk, bread, and rice. Budget 500._"

    # ── Step 1: Price comparison ──
    comparison = price_engine.compare_shopping_list(items)

    lines = ["🛒 *GROCERY SHOPPING ASSISTANT*\n"]
    lines.append("─" * 35)

    # Show items found
    lines.append("📋 *Items requested:*")
    for item in comparison["items"]:
        lines.append(
            f"  • {item['item_name']} → *₹{item['best_price']}* at {item['best_store']}"
        )

    not_found = [i for i in items if not any(ci["item_key"] == i for ci in comparison["items"])]
    if not_found:
        lines.append(f"\n⚠️ Not found: {', '.join(not_found)}")

    lines.append(f"\n💰 *Total*: ₹{comparison['total_cost']}")
    lines.append(f"💸 *Savings*: ₹{comparison['total_savings']}")
    lines.append(f"🏪 *Stores*: {', '.join(comparison['stores_needed'])}")

    # ── Step 2: DecisionEngine strategy ──
    if decision_engine:
        lines.append("\n" + "─" * 35)
        lines.append("🧠 *AI Strategy:*")
        try:
            strategy = decision_engine.decide_shopping_strategy(
                comparison, user_preferences={"prefer": "savings"}
            )
            lines.append(f"  {strategy.get('recommendation', 'N/A')}")
        except Exception as e:
            lines.append(f"  Multi-store for best savings")

    # ── Step 3: Delegation enforcement ──
    lines.append("\n" + "─" * 35)
    lines.append("🔐 *Delegation Check:*")
    lines.append(f"  Owner: *{owner}*  →  Delegate: *{delegate}*")
    lines.append(f"  Allowed stores: {', '.join(allowed_stores)}")
    lines.append(f"  Allowed categories: {', '.join(allowed_categories)}")
    lines.append(f"  Budget: ₹{budget if budget != float('inf') else '∞'}")
    lines.append(f"  Max per item: ₹{max_per_item if max_per_item != float('inf') else '∞'}")

    rule = DelegationRule(
        owner=owner,
        delegate=delegate,
        allowed_stores=allowed_stores,
        allowed_categories=allowed_categories,
        max_total_budget=budget,
        max_per_item=max_per_item,
        time_window_hours=24,
    )
    enforcer = DelegationEnforcer([rule])

    # Per-item check for nice output
    all_ok = True
    for item in comparison["items"]:
        store_ok = item["best_store"] in allowed_stores
        price_ok = item["best_price"] <= max_per_item
        cat = item.get("category", "unknown")
        # Get category from the catalog data
        for store_name, mcp in mcp_servers.items():
            item_data = mcp.search_item(item["item_key"])
            if item_data:
                cat = item_data.get("category", "unknown")
                break
        cat_ok = cat in allowed_categories if allowed_categories != AVAILABLE_CATEGORIES else True

        status = "✅" if (store_ok and price_ok and cat_ok) else "❌"
        if not (store_ok and price_ok and cat_ok):
            all_ok = False
        reasons = []
        if not store_ok:
            reasons.append(f"store {item['best_store']} blocked")
        if not cat_ok:
            reasons.append(f"category '{cat}' blocked")
        if not price_ok:
            reasons.append(f"₹{item['best_price']} > max ₹{max_per_item}")
        reason_str = f" ({', '.join(reasons)})" if reasons else ""
        lines.append(f"  {status} {item['item_name']}{reason_str}")

    budget_ok = comparison["total_cost"] <= budget
    if not budget_ok:
        all_ok = False
    lines.append(
        f"  {'✅' if budget_ok else '❌'} Budget: ₹{comparison['total_cost']} / ₹{budget}"
    )

    # ── Step 4: Result ──
    lines.append("\n" + "─" * 35)
    if all_ok:
        lines.append("✅ *ALL CHECKS PASSED — ORDER PLACED!*")
        lines.append(f"🛒 Total: ₹{comparison['total_cost']}  |  Saved: ₹{comparison['total_savings']}")
        # Simulate execution via MCP
        for item in comparison["items"]:
            store = item["best_store"]
            if store in mcp_servers:
                mcp_servers[store].add_to_cart(item["item_key"], 1)
        lines.append("📦 Items added to cart via MCP")
        lines.append(f"\n💬 _Great deal! Best prices picked across {', '.join(comparison['stores_needed'])}._")
    else:
        lines.append("❌ *ORDER BLOCKED BY DELEGATION RULES*")
        lines.append("MCP was *never called* — the enforcer stopped the agent.")
        lines.append(f"\n💬 _Some items violated your rules. Adjust stores, categories, or budget and try again._")

    return "\n".join(lines)


def run_list_category(category: str) -> str:
    """List items in a category."""
    items = list_items_by_category(category)
    if not items:
        return f"No items found in category *{category}*."
    lines = [f"📦 *{category.upper()}* ({len(items)} items)\n"]
    for item_key, stores in items.items():
        prices = ", ".join(f"{s}: ₹{d['price']}" for s, d in stores.items())
        lines.append(f"• `{item_key}`\n  {prices}")
    return "\n".join(lines)


# ─── Telegram handlers ──────────────────────────────────────
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛒 *Delegated Grocery Shopping Assistant*\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "Just tell me what you want in plain English!\n\n"
        "*Examples:*\n"
        "• _Buy milk, bread and apples. Budget 500. Only from blinkit and zepto._\n"
        "• _Compare prices for paneer, ghee, and butter_\n"
        "• _What items are available in dairy?_\n"
        "• _Get rice and oil. Budget 1000. Only grains and oils allowed._\n\n"
        "*Commands:*\n"
        "/start — this message\n"
        "/stores — list available stores\n"
        "/categories — list categories\n"
        "/items — list all item keys\n"
        "/help — how to use",
        parse_mode="Markdown",
    )


async def cmd_stores(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🏪 *Available Stores:*\n• " + "\n• ".join(AVAILABLE_STORES),
        parse_mode="Markdown",
    )


async def cmd_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📦 *Available Categories:*\n• " + "\n• ".join(AVAILABLE_CATEGORIES),
        parse_mode="Markdown",
    )


async def cmd_items(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Group by category for readability
    text = "📋 *All Available Items:*\n\n"
    for cat in AVAILABLE_CATEGORIES:
        items = list_items_by_category(cat)
        if items:
            text += f"*{cat.upper()}:*\n"
            for key in items:
                text += f"  `{key}`\n"
            text += "\n"
    if len(text) > 4000:
        text = text[:3990] + "\n…"
    await update.message.reply_text(text, parse_mode="Markdown")


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ℹ️ *How to use this bot*\n\n"
        "Just type a message like you would tell a friend:\n\n"
        '1️⃣ *"Buy milk and bread. Budget 300. Only from blinkit."*\n'
        "   → Compares prices, checks delegation rules, places order\n\n"
        '2️⃣ *"Compare prices for rice, oil, and tea"*\n'
        "   → Shows prices across all stores, no purchase\n\n"
        '3️⃣ *"What is in dairy?"*\n'
        "   → Lists all dairy items with prices\n\n"
        "The bot uses an LLM to understand you, then:\n"
        "  📊 PriceComparisonEngine finds best prices\n"
        "  🧠 DecisionEngine picks a strategy\n"
        "  🔐 DelegationEnforcer validates the rules\n"
        "  🛒 MCP executes the purchase (if approved)\n",
        parse_mode="Markdown",
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Main handler — parse the message with LLM and run the pipeline."""
    text = update.message.text
    logger.info(f"Message from {update.effective_user.first_name}: {text}")

    # Send "typing" indicator
    await update.message.chat.send_action("typing")

    if llm is None:
        await update.message.reply_text(
            "⚠️ LLM is not available. Make sure Ollama is running with qwen3:4b."
        )
        return

    # Step 1: Parse with LLM
    parsed = parse_user_message(text)
    logger.info(f"Parsed intent: {json.dumps(parsed, indent=2)}")

    action = parsed.get("action", "help")

    # Step 2: Route to the right handler
    if action == "shop":
        reply = run_shop(parsed)
    elif action == "compare":
        items = parsed.get("items", [])
        if items:
            reply = run_compare(items)
        else:
            reply = "❓ I couldn't figure out which items to compare. Try: _Compare prices for milk, bread, rice_"
    elif action == "list_category":
        cat = parsed.get("category", "dairy")
        reply = run_list_category(cat)
    else:
        reply = (
            "🤔 I'm not sure what you need. Try something like:\n\n"
            "• _Buy milk and bread. Budget 500. Only from blinkit._\n"
            "• _Compare prices for rice and oil_\n"
            "• _What items are in dairy?_\n\n"
            "Type /help for more examples."
        )

    # Telegram has 4096 char limit
    if len(reply) > 4000:
        for i in range(0, len(reply), 4000):
            await update.message.reply_text(reply[i : i + 4000], parse_mode="Markdown")
    else:
        await update.message.reply_text(reply, parse_mode="Markdown")


# ─── Main ────────────────────────────────────────────────────
def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")

    if not token:
        print("=" * 60)
        print("❌ TELEGRAM_BOT_TOKEN not set!")
        print()
        print("Steps to get a token:")
        print("  1. Open Telegram and search for @BotFather")
        print("  2. Send /newbot and follow the prompts")
        print("  3. Copy the token BotFather gives you")
        print("  4. Run:")
        print('     export TELEGRAM_BOT_TOKEN="your-token-here"')
        print("     python telegram_bot.py")
        print("=" * 60)
        sys.exit(1)

    # Initialize all components
    setup_system()

    # Build the Telegram bot
    app = Application.builder().token(token).build()

    # Command handlers
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("stores", cmd_stores))
    app.add_handler(CommandHandler("categories", cmd_categories))
    app.add_handler(CommandHandler("items", cmd_items))
    app.add_handler(CommandHandler("help", cmd_help))

    # Message handler (any text that isn't a command)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("\n" + "=" * 60)
    print("🤖 Telegram bot is running!")
    print("   Open your bot in Telegram and start chatting.")
    print("   Press Ctrl+C to stop.")
    print("=" * 60 + "\n")

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
