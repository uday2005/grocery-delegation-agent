"""
LangChain-based Grocery Shopping Agent
"""
from typing import List, Dict, Optional
from langchain_community.llms import Ollama
from langchain.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import Tool
from price_comparison import PriceComparisonEngine
from delegation_enforcer import DelegationEnforcer

class GroceryAgent:
    """Main LangChain agent for grocery shopping"""
    
    def __init__(self, price_engine: PriceComparisonEngine, enforcer: DelegationEnforcer, 
                 mcp_servers: Dict, llm=None):
        self.price_engine = price_engine
        self.enforcer = enforcer
        self.mcp_servers = mcp_servers
        self.llm = llm
        self.action_log = []
        self.executor = None
        self.agent = None
        
        # Create tools
        self.tools = self._create_tools()
        
        # Initialize LLM if provided
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize LLM if not provided"""
        if self.llm is None:
            try:
                print("🤖 Initializing LLM (Ollama)...")
                self.llm = Ollama(model="qwen3:4b", temperature=0.2)
                print("✅ LLM initialized successfully")
            except Exception as e:
                print(f"⚠️  LLM not available: {e}")
                return
        
        # Setup agent with LLM
        try:
            self._setup_agent()
        except Exception as e:
            print(f"⚠️  Could not setup agent: {e}")
    
    def _create_tools(self) -> List[Tool]:
        """Create tools for the agent"""
        tools = [
            Tool(
                name="compare_prices",
                func=self._compare_prices,
                description="Compare prices for items across all stores. Input: comma-separated item keys (e.g., 'amul_milk_1l,britannia_bread')"
            ),
            Tool(
                name="find_best_store",
                func=self._find_best_store,
                description="Find the best store for a single item. Input: item key (e.g., 'amul_milk_1l')"
            ),
            Tool(
                name="validate_purchase",
                func=self._validate_purchase,
                description="Validate a purchase against delegation rules. Input format: owner,delegate,item1:item2:item3,total_price (e.g., 'john,friend,amul_milk_1l:britannia_bread,500')"
            ),
            Tool(
                name="execute_purchase",
                func=self._execute_purchase,
                description="Execute a purchase via MCP. Input format: store,item1:item2:item3 (e.g., 'blinkit,amul_milk_1l:britannia_bread')"
            )
        ]
        return tools
    
    def _compare_prices(self, items_str: str) -> str:
        """Compare prices for multiple items"""
        try:
            items = [i.strip() for i in items_str.split(",")]
            result = self.price_engine.compare_shopping_list(items)
            
            self.action_log.append({
                "action": "compare_prices",
                "items": items,
                "result": result
            })
            
            return f"Total cost: ₹{result['total_cost']}, Savings: ₹{result['total_savings']}, Stores needed: {result['stores_needed']}"
        except Exception as e:
            return f"Error comparing prices: {str(e)}"
    
    def _find_best_store(self, item_key: str) -> str:
        """Find best store for a single item"""
        try:
            item_key = item_key.strip()
            result = self.price_engine.find_best_price(item_key)
            
            self.action_log.append({
                "action": "find_best_store",
                "item": item_key,
                "result": result
            })
            
            if result:
                return f"{result['item_name']} is cheapest at {result['best_store']} for ₹{result['best_price']}"
            else:
                return f"Item {item_key} not found"
        except Exception as e:
            return f"Error finding best store: {str(e)}"
    
    def _validate_purchase(self, validation_str: str) -> str:
        """
        Validate a purchase against delegation rules
        Format: owner,delegate,item1:item2:item3,total
        Example: john,friend,amul_milk_1l:britannia_bread,500
        """
        try:
            parts = validation_str.split(",")
            owner = parts[0].strip()
            delegate = parts[1].strip()
            items = [i.strip() for i in parts[2].split(":")]
            total = float(parts[3].strip()) if len(parts) > 3 else None
            
            # Get comparison
            comparison = self.price_engine.compare_shopping_list(items)
            
            # Validate
            is_valid = self.enforcer.validate_delegation(owner, delegate, comparison)
            
            self.action_log.append({
                "action": "validate_purchase",
                "owner": owner,
                "delegate": delegate,
                "items": items,
                "is_valid": is_valid,
                "total": total
            })
            
            status = "APPROVED ✅" if is_valid else "DENIED ❌"
            return f"Validation result: {status}. Total cost: ₹{comparison['total_cost']}"
        except Exception as e:
            return f"Error validating purchase: {str(e)}"
    
    def _execute_purchase(self, purchase_str: str) -> str:
        """
        Execute a purchase via MCP
        Format: store,item1:item2:item3
        Example: blinkit,amul_milk_1l:britannia_bread
        """
        try:
            parts = purchase_str.split(",")
            store = parts[0].strip().lower()
            items = [i.strip() for i in parts[1].split(":")]
            
            if store not in self.mcp_servers:
                return f"Error: Store {store} not available. Available stores: {list(self.mcp_servers.keys())}"
            
            mcp = self.mcp_servers[store]
            results = []
            total_cost = 0
            
            for item in items:
                result = mcp.add_to_cart(item, 1)
                results.append(result)
                
                # Get item price
                item_data = mcp.search_item(item)
                if item_data:
                    total_cost += item_data.get('price', 0)
            
            self.action_log.append({
                "action": "execute_purchase",
                "store": store,
                "items": items,
                "results": results,
                "total_cost": total_cost
            })
            
            return f"✅ Successfully added {len(items)} items to {store} cart. Total: ₹{total_cost}"
        except Exception as e:
            return f"Error executing purchase: {str(e)}"
    
    def _setup_agent(self):
        """Setup ReAct agent with LLM"""
        if self.llm is None:
            raise ValueError("LLM is required for agent setup")
        
        try:
            # Create prompt template for ReAct
            prompt_template = """You are a helpful grocery shopping assistant.
You help users find the best prices across multiple stores and manage delegated purchases.

You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

When comparing prices, use commas to separate items.
When validating or executing purchases, use colons to separate items and commas for other fields.

Begin!

Question: {input}
Thought:{agent_scratchpad}"""
            
            prompt = PromptTemplate(
                input_variables=["input", "agent_scratchpad", "tools", "tool_names"],
                template=prompt_template
            )
            
            # Create agent
            self.agent = create_react_agent(
                llm=self.llm,
                tools=self.tools,
                prompt=prompt
            )
            
            # Create executor
            self.executor = AgentExecutor.from_agent_and_tools(
                agent=self.agent,
                tools=self.tools,
                verbose=False,
                handle_parsing_errors=True,
                max_iterations=10
            )
            print("✅ ReAct agent setup successfully")
        except Exception as e:
            print(f"Error setting up agent: {e}")
            self.agent = None
            self.executor = None
    
    def run(self, query: str) -> str:
        """Run agent with query (uses LLM if available)"""
        if self.executor and self.llm:
            try:
                result = self.executor.invoke({"input": query})
                return result.get("output", "No response")
            except Exception as e:
                print(f"⚠️  Agent error: {e}")
                return self._fallback_response(query)
        else:
            return self._fallback_response(query)
    
    def _fallback_response(self, query: str) -> str:
        """Fallback when agent is not available"""
        return "Agent not fully initialized. Use compare_shopping() or validate_delegation() methods instead."
    
    def compare_shopping(self, items: List[str]) -> Dict:
        """Compare shopping list (works with or without LLM)"""
        result = self.price_engine.compare_shopping_list(items)
        
        self.action_log.append({
            "action": "compare_shopping",
            "items": items,
            "result": result
        })
        
        return result
    
    def validate_delegation(self, owner: str, delegate: str, items: List[str]) -> Dict:
        """Validate delegation (works with or without LLM)"""
        comparison = self.price_engine.compare_shopping_list(items)
        is_valid = self.enforcer.validate_delegation(owner, delegate, comparison)
        
        self.action_log.append({
            "action": "validate_delegation",
            "owner": owner,
            "delegate": delegate,
            "items": items,
            "is_valid": is_valid
        })
        
        return {
            "is_valid": is_valid,
            "comparison": comparison
        }
    
    def execute_shopping(self, store: str, items: List[str]) -> Dict:
        """Execute shopping at a specific store"""
        store = store.lower()
        
        if store not in self.mcp_servers:
            return {"success": False, "error": f"Store {store} not available"}
        
        mcp = self.mcp_servers[store]
        results = []
        total_cost = 0
        
        for item in items:
            result = mcp.add_to_cart(item, 1)
            results.append(result)
            
            # Get item price
            item_data = mcp.search_item(item)
            if item_data:
                total_cost += item_data.get('price', 0)
        
        self.action_log.append({
            "action": "execute_shopping",
            "store": store,
            "items": items,
            "results": results,
            "total_cost": total_cost
        })
        
        return {
            "success": True,
            "store": store,
            "items": items,
            "results": results,
            "total_cost": total_cost
        }
    
    def has_llm(self) -> bool:
        """Check if LLM is available and ready"""
        return self.llm is not None and self.executor is not None
    
    def get_action_log(self) -> List[Dict]:
        """Get log of all actions"""
        return self.action_log
    
    def print_action_log(self):
        """Print action log in readable format"""
        print("\n" + "=" * 80)
        print("ACTION LOG")
        print("=" * 80)
        for i, action in enumerate(self.action_log, 1):
            print(f"\n{i}. {action['action'].upper()}")
            for key, value in action.items():
                if key != "action":
                    if key == "result":
                        print(f"   {key}:")
                        if isinstance(value, dict):
                            for k, v in value.items():
                                print(f"      {k}: {v}")
                    else:
                        print(f"   {key}: {value}")