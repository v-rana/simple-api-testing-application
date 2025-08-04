#!/usr/bin/env python3  
"""  
Simple script to list MCP tools in a formatted way.  
Functionally decoupled for easy reuse and testing.  
"""  
import asyncio  
from typing import List, Dict, Any  
from langchain_core.tools import BaseTool  
from langchain_mcp_adapters.client import MultiServerMCPClient  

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

def format_tool_info(tool: BaseTool) -> str:  
    """  
    Format a single tool's information for display.  
      
    Args:  
        tool: BaseTool object to format  
          
    Returns:  
        Formatted string representation of the tool  
    """  
    lines = [  
        f"🔧 {tool.name}",  
        f"   Description: {tool.description or 'No description available'}",  
    ]  

     
    # Add schema information if available  
    if hasattr(tool, 'args_schema') and tool.args_schema:  
        schema = tool.args_schema.model_json_schema()  
        if 'properties' in schema:  
            lines.append("   Parameters:")  
            for param_name, param_info in schema['properties'].items():  
                param_type = param_info.get('type', 'unknown')  
                param_desc = param_info.get('description', 'No description')  
                required = param_name in schema.get('required', [])  
                req_marker = " (required)" if required else ""  
                lines.append(f"     • {param_name} ({param_type}){req_marker}: {param_desc}")  
      
    return "\n".join(lines)  


def format_tools_list(tools: list) -> str:
    """Format a list of tools for display, with minimal assumptions."""
    if not tools:
        return "No tools found."

    header = f"Found {len(tools)} tool(s):\n" + "=" * 50
    tool_sections = []
    for tool in tools:
        info = [f"🔧 {str(tool)}"]
        # Print attributes if present
        if hasattr(tool, '__dict__'):
            for k, v in tool.__dict__.items():
                info.append(f"   {k}: {v}")
        tool_sections.append("\n".join(info))
    return "\n\n".join([header] + tool_sections)


async def main():  
    """Main function to demonstrate tool listing."""  
    # Configuration for the Playwright MCP server  
    playwright_config = {  
        "API Testing Server": {  
            "url":"http://127.0.0.1:8000/sse",  
            "transport": "sse"  
        }  
    }  
      
    try:  
        print("Connecting to Playwright MCP server...")  
        tools = await get_mcp_tools(playwright_config)  
        print(format_tools_list(tools))  
          
    except Exception as e:  
        print(f"Error connecting to MCP server: {e}")  
        print("Make sure you have npx installed and internet connectivity.")  
  
  
if __name__ == "__main__":  
    asyncio.run(main())
