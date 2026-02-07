from langchain_community.llms import Ollama

# Initialize
llm = Ollama(model="qwen3:4b", temperature=0.1)

# Test
response = llm.invoke(""" I am trying to make and will need you in this ,Compares prices across 3 stores (Zepto, Blinkit, BigBasket)
Finds best deals for shopping lists
Makes smart decisions (cheapest total? fewest stores? fastest delivery?)
Interfaces with MCP servers to execute purchases
Respects delegation boundaries (if acting on behalf of someone)""")
print(response)