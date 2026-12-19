
from copy import deepcopy

from app.agent.tools import build_tools
from app.agent.verifier import verify_tool_result

CLIENT = "globex"

ARGS = {
    "start_date": "2026-11-23",
    "end_date": "2026-12-06"
}


def execute(name):
    tools = {
        tool.name: tool
        for tool in build_tools(CLIENT)
    }
    return tools[name].invoke(ARGS)


def test_correct_campaign_metrics():
    data = execute("campaign_metrics")
    result = verify_tool_result(
        CLIENT, "campaign_metrics", ARGS, data
    )
    assert result["status"] == "passed"


def test_incorrect_campaign_metrics():
    data = deepcopy(execute("campaign_metrics"))
    data["metrics"]["cpa"] = 99999

    result = verify_tool_result(
        CLIENT, "campaign_metrics", ARGS, data
    )
    assert result["status"] == "failed"


def test_correct_change_history():
    data = execute("change_history")

    result = verify_tool_result(
        CLIENT, "change_history", ARGS, data
    )
    assert result["status"] == "passed"


def test_modified_change_history():
    data = deepcopy(execute("change_history"))
    assert data
    data[0]["new_value"] = "FAKE_VALUE"

    result = verify_tool_result(
        CLIENT, "change_history", ARGS, data
    )
    assert result["status"] == "failed"


def test_missing_change_event():
    data = deepcopy(execute("change_history"))
    assert data
    data.pop()

    result = verify_tool_result(
        CLIENT, "change_history", ARGS, data
    )
    assert result["status"] == "failed"


def test_wrong_client():
    data = deepcopy(execute("campaign_metrics"))
    data["client_id"] = "acme"

    result = verify_tool_result(
        CLIENT, "campaign_metrics", ARGS, data
    )
    assert result["status"] == "failed"
