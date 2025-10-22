import asyncio
import sys
import json
from typing import Optional
from contextlib import AsyncExitStack
from collections import deque

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv
from llm_service import get_groq_service
import os
load_dotenv()  # load environment variables from .env

MAX_TURNS = int(os.getenv("MAX_TURNS", 10)) # Maximum number of conversation turns to keep in memory

class MCPClient:
    def __init__(self):
        # Initialize session and client objects
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()
        self.groq_service = get_groq_service()
        self.history = deque(maxlen=MAX_TURNS * 2)  # chat turns: {"role": "...", "content": "..."}

    async def connect_to_server(self, server_script_path: str):
        """Connect to an MCP server

        Args:
            server_script_path: Path to the server script (.py or .js)
        """
        is_python = server_script_path.endswith('.py')
        is_js = server_script_path.endswith('.js')
        if not (is_python or is_js):
            raise ValueError("Server script must be a .py or .js file")

        if is_python:
            # Try uv first, fallback to python if uv is not available
            import shutil
            if shutil.which("uv"):
                command = "uv"
                args = ["run", "python", server_script_path]
            else:
                command = "python"
                args = [server_script_path]
        else:
            command = "node"
            args = [server_script_path]
        
        server_params = StdioServerParameters(
            command=command,
            args=args,
            env=os.environ.copy()
        )

        stdio_transport = await self.exit_stack.enter_async_context(stdio_client(server_params))
        self.stdio, self.write = stdio_transport
        self.session = await self.exit_stack.enter_async_context(ClientSession(self.stdio, self.write))

        await self.session.initialize()

        # List available tools
        response = await self.session.list_tools()
        tools = response.tools
        print("\nConnected to server with tools:", [tool.name for tool in tools])

    async def process_query(self, query: str) -> str:
        """Process a query using Groq (Llama) and available MCP tools"""
        # Build OpenAI-style tool specs from MCP tools
        tool_list = (await self.session.list_tools()).tools
        oa_tools = [{
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description or "",
                "parameters": t.inputSchema  # already JSON Schema
            }
        } for t in tool_list]

        # System prompt
        system_message = {
            "role": "system",
            "content": "You are a helpful assistant. When answering questions, provide responses in natural language format. Do not include tables, markdown tables, or tabular data in your answers. Present information in paragraph form or as simple lists."
        }

        # Reuse memory from previous conversations
        messages = [system_message] + list(self.history) + [{"role": "user", "content": query}]
        final_text: list[str] = []
        rounds = 0

        while True:
            rounds += 1
            if rounds > 6:
                break  # safety guard

            resp = self.groq_service.client.chat.completions.create(
                model=self.groq_service.model,
                messages=messages,
                tools=oa_tools,
                tool_choice="auto",
                temperature=0.2,
                max_tokens=1000,
            )

            msg = resp.choices[0].message
            if msg.content:
                final_text.append(msg.content)

            tool_calls = msg.tool_calls or []
            if not tool_calls:
                # Store assistant reply in memory for next turn
                for m in (messages + [{"role": "assistant", "content": msg.content or ""}]):
                    self.history.append(m)
                break  # model didn't request tools → done

            # 1) Append assistant message INCLUDING tool_calls
            messages.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments or "{}",
                        },
                    } for tc in tool_calls
                ],
            })

            # 2) Execute tools and append one tool result message per call
            for tc in tool_calls:
                name = tc.function.name
                args = json.loads(tc.function.arguments or "{}")
                result = await self.session.call_tool(name, args)
                
                # Extract text from MCP result content
                content_text = "".join(getattr(item, "text", str(item)) for item in (result.content or []))
                
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "name": name,
                    "content": content_text,
                })

        return "\n".join(x for x in final_text if x)

    async def chat_loop(self):
        """Run an interactive chat loop"""
        print("\nMCP Client Started!")
        print("Type your queries or 'quit' to exit.")

        while True:
            try:
                query = input("\nQuery: ").strip()

                if query.lower() == 'quit':
                    break

                response = await self.process_query(query)
                print("\n" + response)

            except Exception as e:
                print(f"\nError: {str(e)}")

    async def cleanup(self):
        """Clean up resources"""
        await self.exit_stack.aclose()


async def main():
    if len(sys.argv) < 2:
        print("Usage: python client.py <path_to_server_script>")
        sys.exit(1)

    client = MCPClient()
    try:
        await client.connect_to_server(sys.argv[1])
        await client.chat_loop()
    finally:
        await client.cleanup()

if __name__ == "__main__":
    asyncio.run(main())