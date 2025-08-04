import asyncio
from typing import List, Dict, Any  
from langchain_core.tools import BaseTool  
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

import os

async def execute_test_case_with_mcp(test_case):
    """
    Executes a single test case using the MultiServerMCPClient and agent.
    test_case: dict with keys 'name', 'method', 'endpoint', 'payload', 'expected_status'
    Returns the agent's response.
    """
    client = MultiServerMCPClient(
        {
            "playwright": {
                "command": "node",
                # Fix the path - use forward slashes or escaped backslashes
                "args": ["C:/Users/varun/Desktop/tcs/playwright-mcp/mcp-playwright/dist/index.js"],
                "transport": "stdio",
            }
        }
    )
    tools = await client.get_tools()
    print("Tools available:", tools)
    agent = create_react_agent("gpt-4", tools)

    # Construct a message for the agent
    message = (
        f"Execute the following API test case:\n"
        f"- Name: {test_case.get('name')}\n"
        f"- Method: {test_case.get('method')}\n"
        f"- Endpoint: {test_case.get('endpoint')}\n"
        f"- Payload: {test_case.get('payload')}\n"
        f"- Expected Status: {test_case.get('expected_status')}\n"
        f"Call the endpoint and return the result."
    )
    response = await agent.ainvoke({"messages": message})
    return response

async def execute_multiple_test_cases_with_mcp(test_cases):
    """
    Executes multiple test cases using the MultiServerMCPClient and agent.
    test_cases: list of dicts, each with keys 'name', 'method', 'endpoint', 'payload', 'expected_status'
    Returns a list of responses (one per test case).
    """
    client = MultiServerMCPClient(
        {
            "playwright": {
                "command": "node",
                "args": ["C:/Users/varun/Desktop/tcs/playwright-mcp/mcp-playwright/dist/index.js"],
                "transport": "stdio",
            }
        }
    )
    tools = await client.get_tools()
    agent = create_react_agent("gpt-4", tools)

    results = []
    for test_case in test_cases:
        message = (
            f"Execute the following API test case:\n"
            f"- Name: {test_case.get('name')}\n"
            f"- Method: {test_case.get('method')}\n"
            f"- Endpoint: {test_case.get('endpoint')}\n"
            f"- Payload: {test_case.get('payload')}\n"
            f"- Expected Status: {test_case.get('expected_status')}\n"
            f"Call the endpoint and return the result."
        )
        try:
            response = await agent.ainvoke({"messages": message})
            results.append({"test_case": test_case, "result": response})
        except Exception as e:
            results.append({"test_case": test_case, "result": f"Error: {e}"})
    return results

# Example usage:
# if __name__ == "__main__":
#     test_cases = [
#         {
#             "name": "Positive test - Get item",
#             "method": "GET",
#             "endpoint": "/items/123",
#             "payload": None,
#             "expected_status": 200
#         },
#         {
#             "name": "Negative test - Not found",
#             "method": "GET",
#             "endpoint": "/items/999",
#             "payload": None,
#             "expected_status": 404
#         }
#     ]
#     results = asyncio.run(execute_multiple_test_cases_with_mcp(test_cases))
#     print(results)
async def get_mcp_tools(server_config: Dict[str, Any]) -> List[BaseTool]:  
    """  
    Get tools from MCP server configuration.  
      
    Args:  
        server_config: Dictionary mapping server names to connection configs  
          
    Returns:  
        List of BaseTool objects from the MCP servers  
    """  
    client = MultiServerMCPClient(server_config)  
    return await client.get_tools()  

# Existing main() for demo purposes
async def main():
    playwright_config = {  
        "API Testing Server": {  
            "url":"http://127.0.0.1:8001/sse",  
            "transport": "sse"  
        }  
    }  
      
    try:  
        print("Connecting to Playwright MCP server...")  
        tools = await get_mcp_tools(playwright_config)  
        agent = create_react_agent("gpt-4", tools)
 
        playwright_response = await agent.ainvoke({
            "messages": "for a api with base: http://127.0.0.1:8000/ check the /health get endpoint, using appropriate tools and give test result and tool usage details."
        })
        
        print(playwright_response)
          
    except Exception as e:  
        print(f"Error connecting to MCP server: {e}")  
        print("Make sure you have npx installed and internet connectivity.")  
    


# Run the async function
asyncio.run(main())