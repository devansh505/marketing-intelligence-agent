
import json

from langchain_core.messages import (
    HumanMessage,
    ToolMessage
)

from app.agent.tools import build_tools
from app.agent.planner import build_plan
from app.agent.scoped_response import render_device_response


def generate_response(device):

    tools = {
        tool.name: tool
        for tool in build_tools("globex")
    }

    data = tools["contributions"].invoke({
        "old_start": "2026-11-23",
        "old_end": "2026-11-29",
        "new_start": "2026-11-30",
        "new_end": "2026-12-06",
        "group_by": "device"
    })

    messages = [
        HumanMessage(
            content=f"Focus only on {device} performance"
        ),
        ToolMessage(
            content=json.dumps(data),
            name="contributions",
            tool_call_id="test-001"
        )
    ]

    plan = build_plan(messages)

    return render_device_response(messages, plan)


def test_desktop_response():

    response = generate_response("desktop")

    assert "44.36" in response
    assert "60.44" in response
    assert "13.35" in response
    assert "78.96%" in response
    assert "MOBILE contribution" not in response


def test_mobile_response():

    response = generate_response("mobile")

    assert "56.02" in response
    assert "75.28" in response
    assert "21.04%" in response
    assert "DESKTOP contribution" not in response


def test_source_evidence():

    response = generate_response("desktop")

    assert "ads_campaign_daily.json" in response
    assert "globex-adscamp-" in response
    assert "2026-11-23" in response
    assert "2026-12-06" in response


def test_causal_limitation():

    response = generate_response("desktop")

    assert "not confirmed business causes" in response
