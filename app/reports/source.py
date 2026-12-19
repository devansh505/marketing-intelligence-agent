
from langgraph.checkpoint.sqlite import SqliteSaver

from langchain_core.messages import (
    AIMessage,
    HumanMessage
)

from app.config import validate_client
from app.memory.store import DB_PATH

from app.agent.response_guard import guard_response
from app.agent.completeness import check_completeness
from app.agent.planner import build_plan


def get_investigation_response(
    client,
    session_id
):

    validate_client(client)

    if (
        not session_id
        or not session_id.strip()
        or ":" in session_id
        or len(session_id) > 100
    ):

        raise ValueError("Invalid session ID")

    config = {
        "configurable": {
            "thread_id": f"{client}:{session_id}"
        }
    }

    with SqliteSaver.from_conn_string(
        str(DB_PATH)
    ) as memory:

        checkpoint = memory.get(config)

    if not checkpoint:

        raise FileNotFoundError(
            "Conversation not found"
        )

    messages = checkpoint.get(
        "channel_values", {}
    ).get(
        "messages", []
    )

    return verified_content(client, messages)


def verified_content(client, messages):
    if not messages:

        raise ValueError(
            "Conversation is empty"
        )

    message = messages[-1]

    if not isinstance(message, AIMessage):

        raise ValueError(
            "Investigation has not finished"
        )

    if message.tool_calls:

        raise ValueError(
            "Investigation is still running"
        )

    content = message.content

    if not isinstance(content, str):

        raise ValueError(
            "Invalid investigation response"
        )

    if (
        "### Independent tool verification"
        not in content
    ):

        raise ValueError(
            "No verified investigation available"
        )

    if (
        "Unverified analytical results withheld"
        in content
    ):

        raise ValueError(
            "Investigation failed verification"
        )

    guard = guard_response(
        client,
        messages
    )

    if not guard["allowed"]:

        raise ValueError(
            "Investigation failed verification"
        )

    results = guard["verification"]["results"]

    if not results or not any(
        item["status"] == "passed"
        for item in results
    ):

        raise ValueError(
            "No verified numerical evidence"
        )

    plan = build_plan(messages, client)

    coverage = check_completeness(
        messages,
        plan
    )

    if not coverage["complete"]:

        raise ValueError(
            "Investigation is incomplete"
        )

    return content


def draft_from_history(client, session_id, messages):
    from app.reports.store import save_report
    from app.agent.completeness import latest_analysis, get_executed_tools
    from app.agent.findings import counting_assessment

    prior = latest_analysis(messages)
    try:
        content = verified_content(client, prior)
    except ValueError:
        return "Please complete a verified investigation before requesting a report draft."
    summary = content.split("### Executed analysis and source evidence")[0].strip()
    if "## Executive summary" in summary:
        summary = "## Executive summary" + summary.split("## Executive summary", 1)[1].split("## Campaign drivers")[0]
    else:
        summary = summary.split("\n---")[0]
    assessment = counting_assessment(get_executed_tools(prior))
    if assessment:
        note = "## Conversion counting assessment\n\n" + assessment
        content = note + "\n\n" + content
        summary = summary.strip() + "\n\n" + note
    report = save_report(client, session_id, "Client report draft",
                         f"For analyst review.\n\n{content}")
    return (f"Draft saved in Saved Reports. Report ID: {report['report_id']}\n\n"
            + summary.strip())
