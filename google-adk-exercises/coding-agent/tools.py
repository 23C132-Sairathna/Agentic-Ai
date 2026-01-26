import os
import asyncio
from typing import Any, Dict, List
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from google.adk.tools import FunctionTool

# File System Tools
def write_file_tool(path: str, content: str) -> str:
    """Writes content to a file. Overwrites if exists.
    
    Args:
        path: The absolute path to the file.
        content: The text content to write.
    """
    try:
        #os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            f.write(content)
        return f"Successfully wrote to {path}"
    except Exception as e:
        return f"Error writing file: {e}"

def read_file_tool(path: str) -> str:
    """Reads content from a file.
    
    Args:
        path: The absolute path to the file.
    """
    try:
        with open(path, 'r') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"

def list_directory_tool(path: str) -> str:
    """Lists files in a directory.
    
    Args:
        path: The absolute path to the directory.
    """
    try:
        return str(os.listdir(path))
    except Exception as e:
        return f"Error listing directory: {e}"

# MCP Integration
MCP_SERVER_SCRIPT = "/Users/naveen/github-public/agentic-ai-course/java-compiler-mcp/dist/index.js"

class McpClient:
    def __init__(self):
        self.session = None
        self.exit_stack = None

    async def connect(self):
        server_params = StdioServerParameters(
            command="node",
            args=[MCP_SERVER_SCRIPT],
            env=os.environ
        )
        self.client = stdio_client(server_params)
        self.read, self.write = await self.client.__aenter__()
        self.session = ClientSession(self.read, self.write)
        await self.session.__aenter__()
        await self.session.initialize()

    async def close(self):
        if self.session:
            await self.session.__aexit__(None, None, None)
        if self.client:
            await self.client.__aexit__(None, None, None)

    async def compile(self, args: str) -> str:
        """Compiles Java code using javac.
        
        Args:
            args: Command line arguments for javac (e.g., 'Test.java').
        """
        if not self.session:
            raise RuntimeError("MCP Session not initialized")
        result = await self.session.call_tool("compile", arguments={"args": args})
        return result.content[0].text

    async def run(self, args: str) -> str:
        """Runs Java code using java.
        
        Args:
            args: Command line arguments for java (e.g., 'Test').
        """
        if not self.session:
            raise RuntimeError("MCP Session not initialized")
        result = await self.session.call_tool("run", arguments={"args": args})
        return result.content[0].text
    
    async def set_cwd(self, path: str) -> str:
        """Changes the current working directory for subsequent commands.
        
        Args:
            path: The directory path.
        """
        if not self.session:
            raise RuntimeError("MCP Session not initialized")
        result = await self.session.call_tool("set_cwd", arguments={"path": path})
        os.chdir(path)
        return result.content[0].text

# Wrapper functions for ADK to bind to instance methods (helper for main)
# Since we need a single instance of MCP client shared across tools, we will instantiate it in main
# and create closures or partials, but for simplicity in declaration here, we'll keep them properly typed.

def get_tools_list(mcp_client: McpClient) -> List[FunctionTool]:
    """Returns a list of ADK FunctionTools."""
    return [
        FunctionTool(write_file_tool),
        FunctionTool(read_file_tool),
        FunctionTool(list_directory_tool),
        FunctionTool(mcp_client.compile),
        FunctionTool(mcp_client.run),
        FunctionTool(mcp_client.set_cwd)
    ]
