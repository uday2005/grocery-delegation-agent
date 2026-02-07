"""
ArmorIQ Platform Integration
=============================
Client for registering MCP servers, creating policies, and validating
agent actions via the ArmorIQ platform (platform.armoriq.ai).

Falls back to local validation if the platform is unreachable.
"""

import json
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

# ─── MCP Server Definitions ─────────────────────────────────
MCP_SERVERS = {
    "zepto": {
        "name": "Zepto Grocery MCP",
        "uri": "mcp://zepto-grocery",
        "url": "http://localhost:8001",
        "description": "Zepto quick-commerce grocery store — 54 items across 8 categories",
        "capabilities": [
            "search_item", "get_price", "list_items",
            "add_to_cart", "checkout", "list_categories",
        ],
    },
    "blinkit": {
        "name": "Blinkit Grocery MCP",
        "uri": "mcp://blinkit-grocery",
        "url": "http://localhost:8002",
        "description": "Blinkit quick-commerce grocery store — 54 items across 8 categories",
        "capabilities": [
            "search_item", "get_price", "list_items",
            "add_to_cart", "checkout", "list_categories",
        ],
    },
    "bigbasket": {
        "name": "BigBasket Grocery MCP",
        "uri": "mcp://bigbasket-grocery",
        "url": "http://localhost:8003",
        "description": "BigBasket online grocery store — 54 items across 8 categories",
        "capabilities": [
            "search_item", "get_price", "list_items",
            "add_to_cart", "checkout", "list_categories",
        ],
    },
}

# ─── Default Grocery Policy ─────────────────────────────────
DEFAULT_POLICY = {
    "name": "Grocery Delegation Policy",
    "description": "Controls what a delegated grocery shopping agent can do",
    "rules": {
        "allowed_stores": ["zepto", "blinkit", "bigbasket"],
        "allowed_categories": [
            "dairy", "bakery", "oils", "grains", "beverages",
            "spices", "vegetables", "fruits", "snacks",
        ],
        "blocked_categories": ["electronics", "alcohol", "tobacco"],
        "max_total_budget": 5000,
        "max_per_item": 1000,
        "require_price_comparison": True,
        "prefer_cheapest": True,
    },
}


class ArmorIQClient:
    """
    Client that talks to the ArmorIQ platform.
    Falls back to local validation when the platform is unreachable.
    """

    def __init__(self, api_key: str = "armoriq-hackathon-2026", base_url: str = "https://platform.armoriq.ai/api"):
        self.api_key = api_key
        self.base_url = base_url
        self.registered_mcps: Dict[str, dict] = {}
        self.policies: List[dict] = []
        self._platform_available = False

        # Try to reach the platform once
        try:
            import urllib.request
            req = urllib.request.Request(
                f"{self.base_url}/health",
                headers={"Authorization": f"Bearer {self.api_key}"},
            )
            urllib.request.urlopen(req, timeout=3)
            self._platform_available = True
            logger.info("✅ ArmorIQ platform is reachable")
        except Exception:
            self._platform_available = False
            logger.info("ℹ️  ArmorIQ platform not reachable — using local validation")

    # ── MCP Onboarding ───────────────────────────────────────
    def onboard_mcp(self, store_name: str) -> dict:
        """Register a single MCP server with ArmorIQ."""
        server = MCP_SERVERS.get(store_name)
        if not server:
            return {"success": False, "error": f"Unknown store: {store_name}"}

        payload = {
            "name": server["name"],
            "uri": server["uri"],
            "endpoint": server["url"],
            "description": server["description"],
            "capabilities": server["capabilities"],
            "registered_at": datetime.now().isoformat(),
        }

        if self._platform_available:
            try:
                import urllib.request
                data = json.dumps(payload).encode()
                req = urllib.request.Request(
                    f"{self.base_url}/mcp/register",
                    data=data,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    method="POST",
                )
                resp = urllib.request.urlopen(req, timeout=5)
                result = json.loads(resp.read())
                self.registered_mcps[store_name] = {**payload, "platform_id": result.get("id")}
                logger.info(f"✅ Registered {server['name']} on ArmorIQ platform")
                return {"success": True, "platform_id": result.get("id"), **payload}
            except Exception as e:
                logger.warning(f"Platform register failed for {store_name}: {e}")

        # Local fallback
        self.registered_mcps[store_name] = payload
        logger.info(f"📋 Registered {server['name']} locally (ArmorIQ fallback)")
        return {"success": True, "mode": "local", **payload}

    def onboard_all_grocery_mcps(self) -> dict:
        """Register all three grocery MCP servers."""
        results = {}
        for store in MCP_SERVERS:
            results[store] = self.onboard_mcp(store)
        return results

    # ── Policy Management ────────────────────────────────────
    def create_policy(
        self,
        allowed_stores: List[str] = None,
        allowed_categories: List[str] = None,
        blocked_categories: List[str] = None,
        max_total_budget: float = 5000,
        max_per_item: float = 1000,
    ) -> dict:
        """Create a delegation policy."""
        policy = {
            "name": "Grocery Delegation Policy",
            "created_at": datetime.now().isoformat(),
            "rules": {
                "allowed_stores": allowed_stores or DEFAULT_POLICY["rules"]["allowed_stores"],
                "allowed_categories": allowed_categories or DEFAULT_POLICY["rules"]["allowed_categories"],
                "blocked_categories": blocked_categories or DEFAULT_POLICY["rules"]["blocked_categories"],
                "max_total_budget": max_total_budget,
                "max_per_item": max_per_item,
                "require_price_comparison": True,
                "prefer_cheapest": True,
            },
        }

        if self._platform_available:
            try:
                import urllib.request
                data = json.dumps(policy).encode()
                req = urllib.request.Request(
                    f"{self.base_url}/policies",
                    data=data,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    method="POST",
                )
                resp = urllib.request.urlopen(req, timeout=5)
                result = json.loads(resp.read())
                policy["platform_id"] = result.get("id")
                logger.info("✅ Policy created on ArmorIQ platform")
            except Exception as e:
                logger.warning(f"Platform policy creation failed: {e}")

        self.policies.append(policy)
        return policy

    # ── Action Validation ────────────────────────────────────
    def validate_action(self, action: dict, policy: dict = None) -> dict:
        """
        Validate an agent action against the active policy.
        Returns { "allowed": bool, "reason": str, "details": dict }
        """
        pol = policy or (self.policies[-1] if self.policies else DEFAULT_POLICY)
        rules = pol.get("rules", DEFAULT_POLICY["rules"])

        if self._platform_available:
            try:
                import urllib.request
                payload = {"action": action, "policy": pol}
                data = json.dumps(payload).encode()
                req = urllib.request.Request(
                    f"{self.base_url}/validate",
                    data=data,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    method="POST",
                )
                resp = urllib.request.urlopen(req, timeout=5)
                return json.loads(resp.read())
            except Exception as e:
                logger.warning(f"Platform validation failed, using local: {e}")

        # Local validation fallback
        return self._local_validate(action, rules)

    def _local_validate(self, action: dict, rules: dict) -> dict:
        """Validate an action using local rules (ArmorIQ fallback)."""
        violations = []
        details = {}

        store = action.get("store", "")
        category = action.get("category", "")
        price = action.get("price", 0)
        total = action.get("total", 0)

        # Store check
        if store and store not in rules.get("allowed_stores", []):
            violations.append(f"Store '{store}' is not allowed")
            details["store_blocked"] = True

        # Category check
        if category in rules.get("blocked_categories", []):
            violations.append(f"Category '{category}' is blocked")
            details["category_blocked"] = True

        if category and rules.get("allowed_categories") and category not in rules["allowed_categories"]:
            violations.append(f"Category '{category}' is not in allowed list")
            details["category_not_allowed"] = True

        # Price check
        max_per_item = rules.get("max_per_item", float("inf"))
        if price > max_per_item:
            violations.append(f"Price ₹{price} exceeds max ₹{max_per_item}")
            details["price_exceeded"] = True

        # Budget check
        max_budget = rules.get("max_total_budget", float("inf"))
        if total > max_budget:
            violations.append(f"Total ₹{total} exceeds budget ₹{max_budget}")
            details["budget_exceeded"] = True

        allowed = len(violations) == 0
        return {
            "allowed": allowed,
            "reason": "All checks passed" if allowed else "; ".join(violations),
            "details": details,
            "validated_by": "armoriq-local-enforcer",
        }

    # ── Status / Info ────────────────────────────────────────
    def get_registered_mcps(self) -> dict:
        return self.registered_mcps

    def get_policies(self) -> list:
        return self.policies

    def print_status(self):
        """Print current ArmorIQ integration status."""
        mode = "🌐 Platform" if self._platform_available else "💻 Local"
        print(f"\n{'='*50}")
        print(f"🛡️  ArmorIQ Integration Status — {mode}")
        print(f"{'='*50}")
        print(f"\n📡 Registered MCP Servers ({len(self.registered_mcps)}):")
        for name, info in self.registered_mcps.items():
            print(f"  • {info.get('name', name)}")
            print(f"    URI: {info.get('uri', 'N/A')}")
            print(f"    Endpoint: {info.get('endpoint', info.get('url', 'N/A'))}")
        print(f"\n📜 Active Policies ({len(self.policies)}):")
        for i, pol in enumerate(self.policies):
            r = pol.get("rules", {})
            print(f"  [{i+1}] {pol.get('name', 'Unnamed')}")
            print(f"      Stores: {r.get('allowed_stores', [])}")
            print(f"      Categories: {r.get('allowed_categories', [])}")
            print(f"      Blocked: {r.get('blocked_categories', [])}")
            print(f"      Budget: ₹{r.get('max_total_budget', '∞')} | Per-item: ₹{r.get('max_per_item', '∞')}")
        print()


# ─── Quick test ──────────────────────────────────────────────
if __name__ == "__main__":
    client = ArmorIQClient()

    # 1. Register all MCP servers
    print("Registering MCP servers …")
    client.onboard_all_grocery_mcps()

    # 2. Create a policy
    print("Creating delegation policy …")
    client.create_policy(
        allowed_stores=["zepto", "blinkit", "bigbasket"],
        allowed_categories=["dairy", "bakery", "oils", "grains", "beverages", "spices", "vegetables", "fruits", "snacks"],
        blocked_categories=["electronics", "alcohol", "tobacco"],
        max_total_budget=5000,
        max_per_item=1000,
    )

    # 3. Validate some actions
    print("\n🧪 Validation Tests:")

    # ✅ Should pass
    result = client.validate_action({
        "store": "zepto", "item": "amul_milk_1l",
        "category": "dairy", "price": 65, "total": 65,
    })
    print(f"  Milk from Zepto: {'✅ ALLOWED' if result['allowed'] else '❌ BLOCKED'} — {result['reason']}")

    # ❌ Should fail — electronics blocked
    result = client.validate_action({
        "store": "blinkit", "item": "iphone_15",
        "category": "electronics", "price": 134900, "total": 134900,
    })
    print(f"  iPhone from Blinkit: {'✅ ALLOWED' if result['allowed'] else '❌ BLOCKED'} — {result['reason']}")

    # ❌ Should fail — budget exceeded
    result = client.validate_action({
        "store": "zepto", "item": "ghee_500g",
        "category": "oils", "price": 374, "total": 6000,
    })
    print(f"  Ghee (₹6000 total): {'✅ ALLOWED' if result['allowed'] else '❌ BLOCKED'} — {result['reason']}")

    # 4. Print status
    client.print_status()
