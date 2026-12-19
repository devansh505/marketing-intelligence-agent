
import json
import logging

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from pydantic import BaseModel, Field

from app.memory.store import stream_chat
from app.agent.llm import ModelBusy
from app.security.auth import get_current_client
from app.reports.routes import router as reports_router


logger = logging.getLogger(__name__)


app = FastAPI(
    title="Marketing Intelligence Agent",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=[
        "Authorization",
        "Content-Type"
    ]
)


app.include_router(reports_router)


class ChatRequest(BaseModel):

    client_id: str | None = None

    session_id: str = Field(
        min_length=1,
        max_length=100
    )

    message: str = Field(
        min_length=1,
        max_length=10000
    )


@app.get("/")
def home():

    return {
        "message": "Marketing Agent API is running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.get("/auth/verify")
def verify_client(
    client_id: str = Depends(get_current_client)
):

    return {
        "authenticated": True,
        "client_id": client_id
    }


def encode_event(event):

    return (
        "data: "
        + json.dumps(event, ensure_ascii=False)
        + "\n\n"
    )


@app.get("/chat/history")
def chat_history(session_id: str, client_id: str = Depends(get_current_client)):
    from app.memory.store import get_session_agent
    if not session_id.strip() or ":" in session_id or len(session_id) > 100:
        raise HTTPException(status_code=400, detail="Invalid session ID.")
    with get_session_agent(client_id, session_id) as (agent, config):
        messages = agent.get_state(config).values.get("messages", [])
    return [
        {"role": "user" if msg.type == "human" else "assistant", "content": msg.content}
        for msg in messages if msg.type in {"human", "ai"} and not getattr(msg, "tool_calls", [])
        and isinstance(msg.content, str)
    ]


@app.post("/chat")
def chat_endpoint(
    request: ChatRequest,
    client_id: str = Depends(get_current_client)
):

    if (
        request.client_id is not None
        and request.client_id != client_id
    ):

        raise HTTPException(
            status_code=403,
            detail="Cross-client access is forbidden."
        )

    if (
        ":" in request.session_id
        or not request.session_id.strip()
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid session ID."
        )

    def generate():

        try:

            for event in stream_chat(
                client_id,
                request.session_id,
                request.message
            ):

                yield encode_event(event)

        except ModelBusy:
            yield encode_event({"type": "answer", "answer": "Model rate limit reached. Please retry in a minute."})
            yield encode_event({"type": "done"})
        except Exception as error:

            message = str(error).lower()

            if (
                "content_filter" in message
                or "content management policy" in message
                or "response was filtered" in message
            ):

                yield encode_event({
                    "type": "answer",
                    "answer": (
                        "This request was blocked by "
                        "a security policy. Please ask "
                        "questions related to your "
                        "authorized marketing workspace."
                    )
                })

                yield encode_event({
                    "type": "done"
                })

            else:

                logger.error(
                    "Streaming failed: %s",
                    type(error).__name__
                )

                yield encode_event({
                    "type": "error",
                    "message": (
                        "Unable to process your request."
                    )
                })

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )
