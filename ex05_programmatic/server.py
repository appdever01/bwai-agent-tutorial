"""
Minimal HTTP API that drives the ADK agent from your own FastAPI app.

This does NOT use `adk web`. It demonstrates the shape you'd use in
production: a Runner owned by your app, sessions tied to your users,
and endpoints you control.

Run:
    uvicorn ex05_programmatic.server:app --reload --port 8080

Endpoints:
    POST /sessions                      -> {"session_id": "..."}
    POST /chat   {session_id, message}  -> {"reply": "..."}
    POST /chat/stream {session_id, message}  (Server-Sent Events stream)

Requires .env with GOOGLE_API_KEY set (AI Studio key).
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from google.adk.runners import InMemoryRunner
from google.genai import types
from pydantic import BaseModel, Field

from ex05_programmatic.agent import root_agent


APP_NAME = "programmatic_api"


class CreateSessionResponse(BaseModel):
    session_id: str
    user_id: str


class ChatRequest(BaseModel):
    session_id: str = Field(..., description="Session id returned by POST /sessions")
    user_id: str = Field("api_user", description="Logical user id; reuse per caller")
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    reply: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv()
    app.state.runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)
    try:
        yield
    finally:
        await app.state.runner.close()


app = FastAPI(
    title="ADK Programmatic API",
    version="1.0.0",
    description="Thin HTTP wrapper around an ADK agent using Runner directly.",
    lifespan=lifespan,
)


def _content(text: str) -> types.Content:
    return types.Content(role="user", parts=[types.Part(text=text)])


@app.get("/health", tags=["meta"])
async def health() -> dict:
    return {"status": "ok", "agent": root_agent.name, "model": root_agent.model}


@app.post("/sessions", response_model=CreateSessionResponse, tags=["chat"])
async def create_session(user_id: str = "api_user") -> CreateSessionResponse:
    runner: InMemoryRunner = app.state.runner
    session = await runner.session_service.create_session(
        app_name=runner.app_name,
        user_id=user_id,
    )
    return CreateSessionResponse(session_id=session.id, user_id=user_id)


@app.post("/chat", response_model=ChatResponse, tags=["chat"])
async def chat(req: ChatRequest) -> ChatResponse:
    runner: InMemoryRunner = app.state.runner

    existing = await runner.session_service.get_session(
        app_name=runner.app_name,
        user_id=req.user_id,
        session_id=req.session_id,
    )
    if existing is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown session_id {req.session_id!r} for user {req.user_id!r}",
        )

    chunks: list[str] = []
    async for event in runner.run_async(
        user_id=req.user_id,
        session_id=req.session_id,
        new_message=_content(req.message),
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    chunks.append(part.text)

    return ChatResponse(reply="".join(chunks).strip())


@app.post("/chat/stream", tags=["chat"])
async def chat_stream(req: ChatRequest) -> StreamingResponse:
    runner: InMemoryRunner = app.state.runner

    existing = await runner.session_service.get_session(
        app_name=runner.app_name,
        user_id=req.user_id,
        session_id=req.session_id,
    )
    if existing is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown session_id {req.session_id!r} for user {req.user_id!r}",
        )

    async def event_source() -> AsyncIterator[bytes]:
        async for event in runner.run_async(
            user_id=req.user_id,
            session_id=req.session_id,
            new_message=_content(req.message),
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        yield f"data: {part.text}\n\n".encode("utf-8")
        yield b"event: done\ndata: [DONE]\n\n"

    return StreamingResponse(event_source(), media_type="text/event-stream")
