"""
Simple Tool Integration for Agents
"""

from typing import Any, Dict, List, Callable, Optional
from abc import ABC, abstractmethod
import json


class Tool(ABC):
    """Base tool class"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Tool description"""
        pass
    
    @property
    def parameters(self) -> Dict[str, Any]:
        """Tool parameters schema"""
        return {}
    
    @abstractmethod
    async def execute(self, **kwargs) -> str:
        """Execute tool"""
        pass


class CalculatorTool(Tool):
    """Simple calculator tool"""
    
    @property
    def name(self) -> str:
        return "calculator"
    
    @property
    def description(self) -> str:
        return "Perform mathematical calculations"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "expression": {
                "type": "string",
                "description": "Math expression to evaluate"
            }
        }
    
    async def execute(self, expression: str) -> str:
        """Execute calculation"""
        try:
            result = eval(expression)
            return f"Result: {result}"
        except Exception as e:
            return f"Error: {e}"


class WebSearchTool(Tool):
    """Simulated web search tool"""
    
    @property
    def name(self) -> str:
        return "web_search"
    
    @property
    def description(self) -> str:
        return "Search the web for information"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "query": {
                "type": "string",
                "description": "Search query"
            }
        }
    
    async def execute(self, query: str) -> str:
        """Execute search (mock)"""
        # In production, integrate with actual search API
        return f"Mock search results for: {query}"


class CodeExecutionTool(Tool):
    """Execute Python code (with restrictions)"""
    
    @property
    def name(self) -> str:
        return "code_executor"
    
    @property
    def description(self) -> str:
        return "Execute Python code safely"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "code": {
                "type": "string",
                "description": "Python code to execute"
            }
        }
    
    async def execute(self, code: str) -> str:
        """Execute code (restricted)"""
        # Restricted namespace for safety
        restricted_globals = {
            "__builtins__": {
                "print": print,
                "len": len,
                "range": range,
                "sum": sum,
                "max": max,
                "min": min,
            }
        }
        
        try:
            exec(code, restricted_globals)
            return "Code executed successfully"
        except Exception as e:
            return f"Execution error: {e}"


class ToolRegistry:
    """Registry for managing tools"""
    
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
    
    def register(self, tool: Tool):
        """Register a tool"""
        self.tools[tool.name] = tool
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """Get tool by name"""
        return self.tools.get(name)
    
    async def execute_tool(self, name: str, **kwargs) -> str:
        """Execute a tool"""
        tool = self.get_tool(name)
        if not tool:
            return f"Tool not found: {name}"
        
        return await tool.execute(**kwargs)
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """List all available tools"""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters
            }
            for tool in self.tools.values()
        ]
    
    def get_tools_description(self) -> str:
        """Get formatted tools description for prompts"""
        tools_info = []
        for tool in self.tools.values():
            tools_info.append(f"- {tool.name}: {tool.description}")
        
        return "\n".join(tools_info)


# Default registry
default_registry = ToolRegistry()
default_registry.register(CalculatorTool())
default_registry.register(WebSearchTool())
default_registry.register(CodeExecutionTool())
