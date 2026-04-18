"""
Run the agent from plain Python (no `adk web`, no HTTP).

Usage:
    python -m ex05_programmatic.run_cli "Hello, who are you?"
    python -m ex05_programmatic.run_cli                # interactive REPL

Requires .env with GOOGLE_API_KEY set (AI Studio key).
"""

from __future__ import annotations

import asyncio
import sys

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from google.genai import types

from ex05_programmatic.agent import root_agent


APP_NAME = "programmatic_example"
USER_ID = "local_user"


async def ask(runner: InMemoryRunner, session_id: str, prompt: str) -> str:
    message = types.Content(role="user", parts=[types.Part(text=prompt)])
    chunks: list[str] = []
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session_id,
        new_message=message,
    ):
        content = event.content
        if not content or not content.parts:
            continue
        for part in content.parts:
            if part.text:
                chunks.append(part.text)
    return "".join(chunks).strip()


async def main(argv: list[str]) -> int:
    load_dotenv()

    runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)
    session = await runner.session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
    )

    try:
        if len(argv) > 1:
            prompt = " ".join(argv[1:])
            print(await ask(runner, session.id, prompt))
            return 0

        print("programmatic chat — Ctrl+C to exit")
        while True:
            try:
                prompt = input("you> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
            if not prompt:
                continue
            reply = await ask(runner, session.id, prompt)
            print(f"bot> {reply}")
    finally:
        await runner.close()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv)))
