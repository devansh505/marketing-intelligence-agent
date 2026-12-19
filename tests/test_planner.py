
from langchain_core.messages import HumanMessage

from app.agent.planner import build_plan
from app.agent.planner import filter_tools
from app.agent.tools import build_tools


def test_desktop_scope():

    messages = [
        HumanMessage(
            content="Focus only on desktop performance"
        )
    ]

    plan = build_plan(messages)

    assert plan["scope"] == "device"
    assert plan["device"] == "DESKTOP"


def test_mobile_scope():

    messages = [
        HumanMessage(
            content="Focus only on mobile performance"
        )
    ]

    plan = build_plan(messages)

    assert plan["device"] == "MOBILE"


def test_general_investigation():

    messages = [
        HumanMessage(
            content="Investigate campaigns and devices"
        )
    ]

    plan = build_plan(messages)

    assert plan["scope"] == "general"
    assert plan["allowed_tools"] is None


def test_latest_instruction():

    messages = [
        HumanMessage(
            content="Investigate all campaigns"
        ),
        HumanMessage(
            content="Now focus only on desktop"
        )
    ]

    plan = build_plan(messages)

    assert plan["device"] == "DESKTOP"


def test_tool_filtering():

    messages = [
        HumanMessage(
            content="Focus only on desktop"
        )
    ]

    plan = build_plan(messages)

    tools = filter_tools(
        build_tools("globex"),
        plan
    )

    assert len(tools) == 1
    assert tools[0].name == "contributions"
