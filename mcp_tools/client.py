from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@asynccontextmanager
async def connect():
    server = Path(__file__).with_name("server.py")
    config = StdioServerParameters(command=sys.executable, args=[str(server)])
    async with stdio_client(config) as (reader, writer):
        async with ClientSession(reader, writer, read_timeout_seconds=timedelta(seconds=10)) as session:
            await session.initialize()
            yield session
