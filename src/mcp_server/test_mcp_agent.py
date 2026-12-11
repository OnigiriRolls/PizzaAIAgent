import asyncio

from src.module.agent.pizza_agent import create_calculator_agent


async def main():
    agent = create_calculator_agent()
    print("Starting MCP agent...")
    async with agent:
        print("MCP agent started!")
        result = await asyncio.wait_for(agent.run("Add 10 and 25."), timeout=60)
        print("Result:", result.output)


if __name__ == "__main__":
    asyncio.run(main())
