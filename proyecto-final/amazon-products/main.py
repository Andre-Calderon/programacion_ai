"""Run the demonstration client (the server must be running)."""

import asyncio

from client import demonstrate

if __name__ == "__main__":
    asyncio.run(demonstrate())
