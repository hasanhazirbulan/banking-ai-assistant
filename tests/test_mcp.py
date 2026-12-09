import sys
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_client_discovers_and_calls_the_read_only_tool(self):
        parameters = StdioServerParameters(
            command=sys.executable, args=["-m", "banking_assistant.mcp_server"]
        )
        async with stdio_client(parameters) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                tools = (await session.list_tools()).tools
                self.assertEqual([tool.name for tool in tools], ["lookup_balance"])
                self.assertTrue(tools[0].annotations.readOnlyHint)
                self.assertEqual(tools[0].inputSchema["required"], ["account_id"])
                self.assertEqual(
                    tools[0].inputSchema["properties"]["account_id"]["pattern"],
                    r"^DEMO-[0-9]{3}$",
                )

                result = await session.call_tool("lookup_balance", {"account_id": "DEMO-001"})
                self.assertFalse(result.isError)
                self.assertEqual(result.structuredContent["data"]["amount"], "1250.50")

                result = await session.call_tool("lookup_balance", {"account_id": "DEMO-999"})
                self.assertFalse(result.isError)
                self.assertEqual(result.structuredContent["status"], "not_found")

                result = await session.call_tool("lookup_balance", {"account_id": "not-a-demo"})
                self.assertTrue(result.isError)
