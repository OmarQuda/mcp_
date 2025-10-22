"""
FastAPI web service that exposes MCP client functionality
Allows remote interaction with the MCP server through HTTP endpoints
"""
import asyncio
import os
import sys
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import re

# Add paths to modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'mcp-client'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'db_chat'))

# Import from mcp-client directory
from client import MCPClient

load_dotenv()

# Global MCP client instance
mcp_client: Optional[MCPClient] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    global mcp_client
    
    # Startup: Initialize MCP client and connect to server
    print("🚀 Starting MCP Client Service...")
    mcp_client = MCPClient()
    server_path = os.path.join(os.path.dirname(__file__), 'db_chat', 'db.py')
    
    try:
        await mcp_client.connect_to_server(server_path)
        print("✅ Connected to MCP server successfully!")
    except Exception as e:
        print(f"❌ Failed to connect to MCP server: {e}")
        raise
    
    yield
    
    # Shutdown: Cleanup
    print("🛑 Shutting down MCP Client Service...")
    if mcp_client:
        await mcp_client.cleanup()
    print("✅ Cleanup complete")


app = FastAPI(
    title="MCP Client API",
    description="REST API for interacting with MCP Server",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    response: str
    error: Optional[str] = None


def format_response_text(text: str) -> str:
    """
    Format the response text for better readability
    
    This function improves the formatting of responses from the MCP server:
    - Makes **text** bold (markdown-style)
    - Improves bullet points and lists
    - Adds better spacing and structure
    - Formats section headers
    """
    if not text or not isinstance(text, str):
        return text
    
    # Clean up the text first
    formatted = text.strip()
    
    # Convert markdown-style formatting
    # **text** for bold (keep as is for frontend processing)
    # *text* for italic (keep as is for frontend processing)
    
    # Improve bullet points - standardize to dash format
    formatted = re.sub(r'^[•·▪▫‣⁃]\s*', '- ', formatted, flags=re.MULTILINE)
    
    # Add spacing around section separators
    formatted = re.sub(r'^(-{10,})$', r'\n\1\n', formatted, flags=re.MULTILINE)
    formatted = re.sub(r'^(={10,})$', r'\n\1\n', formatted, flags=re.MULTILINE)
    
    # Improve section headers (lines ending with colon)
    formatted = re.sub(r'^([^:\n]+:)\s*$', r'\n\1\n', formatted, flags=re.MULTILINE)
    
    # Add spacing between major sections (double line breaks)
    formatted = re.sub(r'\n{3,}', '\n\n', formatted)
    
    # Clean up extra whitespace at start/end
    formatted = formatted.strip()
    
    # Add structured formatting for stakeholder lists
    if 'stakeholder' in formatted.lower():
        # Format stakeholder entries better
        formatted = re.sub(
            r'- \*\*(.*?)\*\* – (.*?)(?=\n- \*\*|\n\n|$)', 
            r'- **\1** – \2\n', 
            formatted, 
            flags=re.DOTALL
        )
    
    return formatted


@app.get("/")
async def root():
    """Serve the web interface"""
    static_dir = os.path.join(os.path.dirname(__file__), 'static')
    index_file = os.path.join(static_dir, 'index.html')
    
    
    if os.path.exists(index_file):
        return FileResponse(index_file)
    else:
        # Fallback to JSON response if HTML not found
        return {
            "status": "running",
            "service": "MCP Client API",
            "message": "Use POST /query to interact with the MCP server"
        }


@app.get("/health")
async def health():
    """Health check for monitoring"""
    return {
        "status": "healthy",
        "client_connected": mcp_client is not None
    }


@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a query through the MCP client
    
    The client will:
    1. Send the query to the LLM (Groq)
    2. The LLM will call MCP tools if needed
    3. Return the final response
    """
    if not mcp_client:
        raise HTTPException(status_code=503, detail="MCP client not initialized")
    
    try:
        response = await mcp_client.process_query(request.query)
        # Format the response for better readability
        formatted_response = format_response_text(response)
        return QueryResponse(response=formatted_response)
    except Exception as e:
        return QueryResponse(
            response="",
            error=f"Error processing query: {str(e)}"
        )


@app.get("/tools")
async def list_tools():
    """List available MCP tools"""
    if not mcp_client or not mcp_client.session:
        raise HTTPException(status_code=503, detail="MCP client not initialized")
    
    try:
        tools_response = await mcp_client.session.list_tools()
        tools = [
            {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.inputSchema
            }
            for tool in tools_response.tools
        ]
        return {"tools": tools}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing tools: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

