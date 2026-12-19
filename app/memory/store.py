
from pathlib import Path
from contextlib import contextmanager
from threading import Lock, Event

from langgraph.checkpoint.sqlite import SqliteSaver

from app.agent.graph import build_agent
from app.config import validate_client


DB_DIR = Path(__file__).resolve().parent

DB_PATH = DB_DIR / "sessions.db"


TOOL_LABELS = {
    "grouped_metrics": "Calculating grouped performance",
    "campaign_metrics": "Analyzing campaign performance",
    "keyword_metrics": "Retrieving keyword performance",
    "change_history": "Checking account change history",
    "ga4_traffic": "Analyzing website traffic",
    "landing_pages": "Investigating landing pages",
    "compare_ads": "Comparing advertising performance",
    "contributions": "Calculating CPA contributions",
    "compare_website": "Comparing Google Analytics data",
    "keyword_analysis": "Calculating keyword contributions"
}


registry_lock = Lock()

sessions = {}


@contextmanager
def get_session_agent(
    client,
    session_id,
    cancel_event=None
):

    validate_client(client)

    if (
        not isinstance(session_id, str)
        or not session_id.strip()
        or ":" in session_id
        or len(session_id) > 100
    ):

        raise ValueError("Invalid session ID")

    with SqliteSaver.from_conn_string(
        str(DB_PATH)
    ) as memory:

        agent = build_agent(
            client,
            checkpointer=memory,
            cancel_event=cancel_event
        )

        config = {
            "configurable": {
                "thread_id": f"{client}:{session_id}"
            },
            "recursion_limit": 25
        }

        yield agent, config


def chat(client, session_id, question):

    with get_session_agent(
        client,
        session_id
    ) as (agent, config):

        result = agent.invoke(
            {
                "messages": [
                    ("user", question)
                ]
            },
            config=config
        )

        return result["messages"][-1].content


def execute_stream(
    client,
    session_id,
    question,
    cancel
):

    with get_session_agent(
        client,
        session_id,
        cancel
    ) as (agent, config):

        yield {
            "type": "progress",
            "message": "Understanding your question..."
        }

        answer = None

        for update in agent.stream(
            {
                "messages": [
                    ("user", question)
                ]
            },
            config=config,
            stream_mode="updates"
        ):

            if "agent" in update:

                messages = update["agent"].get(
                    "messages", []
                )

                for message in messages:

                    calls = getattr(
                        message,
                        "tool_calls",
                        []
                    )

                    if calls:

                        for call in calls:

                            name = call["name"]

                            label = TOOL_LABELS.get(
                                name,
                                "Executing analysis"
                            )

                            if name == "contributions":

                                group = call.get(
                                    "args", {}
                                ).get(
                                    "group_by",
                                    "campaign_name"
                                )

                                if group == "device":

                                    label = (
                                        "Calculating device "
                                        "CPA contributions"
                                    )

                                else:

                                    label = (
                                        "Calculating campaign "
                                        "CPA contributions"
                                    )

                            yield {
                                "type": "progress",
                                "message": label + "..."
                            }

                    else:

                        answer = message.content

            if "tools" in update:

                yield {
                    "type": "progress",
                    "message": (
                        "Tool execution completed. "
                        "Evaluating evidence..."
                    )
                }

        if answer is None:

            raise RuntimeError(
                "Agent did not return an answer"
            )

        if isinstance(answer, list):

            answer = "\n".join(
                block.get("text", "")
                for block in answer
                if isinstance(block, dict)
                and block.get("type") == "text"
            )

        if cancel.is_set():

            answer = (
                "Investigation interrupted "
                "by a newer instruction."
            )

        yield {
            "type": "answer",
            "answer": answer
        }

        yield {
            "type": "done"
        }


def stream_chat(
    client,
    session_id,
    question
):

    validate_client(client)

    key = (client, session_id)

    cancel = Event()

    with registry_lock:

        entry = sessions.get(key)

        redirected = entry is not None

        if entry is None:

            entry = {
                "lock": Lock(),
                "latest": cancel,
                "count": 0
            }

            sessions[key] = entry

        else:

            entry["latest"].set()

            entry["latest"] = cancel

        entry["count"] += 1

    try:

        if redirected:

            yield {
                "type": "progress",
                "message": (
                    "Redirect requested. Waiting for "
                    "the previous step to finish..."
                )
            }

        with entry["lock"]:

            if cancel.is_set():

                yield {
                    "type": "answer",
                    "answer": (
                        "Superseded by a newer instruction."
                    )
                }

                yield {"type": "done"}

                return

            if redirected:

                yield {
                    "type": "progress",
                    "message": (
                        "Continuing with your latest "
                        "instruction and saved context..."
                    )
                }

            yield from execute_stream(
                client,
                session_id,
                question,
                cancel
            )

    finally:

        with registry_lock:

            entry["count"] -= 1

            if entry["count"] == 0:

                sessions.pop(key, None)
