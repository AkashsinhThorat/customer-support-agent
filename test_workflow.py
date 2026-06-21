# ruff: noqa: E402
import asyncio

from dotenv import load_dotenv

load_dotenv()

from google.adk.runners import InMemoryRunner
from google.genai import types

from app.agent import app


async def run_query(query: str):
    print(f"\n--- Testing Query: '{query}' ---")
    runner = InMemoryRunner(app=app)
    session = await runner.session_service.create_session(
        app_name="app", user_id="test_user"
    )

    # Run the agent in-memory
    async for event in runner.run_async(
        user_id="test_user",
        session_id=session.id,
        new_message=types.Content(
            role="user", parts=[types.Part.from_text(text=query)]
        ),
    ):
        if event.node_name:
            print(f"[Node: {event.node_name}]")

        # Print content updates (what is shown to the user)
        if event.content and event.content.parts:
            text = "".join(p.text for p in event.content.parts if p.text)
            if text:
                print(f"[Response Part]: {text}")

        # Print final node output
        if event.output is not None:
            print(f"[Node Output]: {event.output}")


async def main():
    # 1. Test shipping related query
    await run_query("How much does it cost to ship a 5lb package?")

    # 2. Test unrelated query
    await run_query("Can you write a poem about stars?")


if __name__ == "__main__":
    asyncio.run(main())
