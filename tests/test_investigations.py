import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from math import fsum
from threading import Event

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app import config
from app.agent import graph
from app.agent.completeness import check_completeness
from app.agent.planner import build_plan
from app.agent.response_guard import guard_response
from app.agent.tools import build_tools
from app.agent.verifier import verify_tool_result
from app.data import loader
from app.data.date_context import get_date_context
from app.main import app
from app.memory import store
from app.reports import store as reports, source
from app.tools.google_ads import get_campaign_metrics
from app.tools.google_analytics import get_landing_pages


CLIENTS = sorted(config.get_available_clients())
CPA = "Cost per conversion on the Search campaigns rose sharply last week. What happened, and what should we tell the client?"
PAGES = "Show individual GA4 landing page performance for Google CPC last week"
SHARE = "What percentage of total Search spending came from desktop last week?"
REPORT = "Draft the explanation for this week's client report"


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB_PATH", tmp_path / "sessions.db")
    monkeypatch.setattr(source, "DB_PATH", store.DB_PATH)
    monkeypatch.setattr(reports, "DB_PATH", tmp_path / "reports.db")
    monkeypatch.setattr(graph, "get_llm", lambda: pytest.fail("Unexpected external request"))
    monkeypatch.setattr("app.security.auth.get_client_tokens",
                        lambda: {c: "test-" + c for c in config.get_available_clients()})


def headers(client):
    return {"Authorization": "Bearer test-" + client}


def ask(http, client, question, session="shared"):
    response = http.post("/chat", headers=headers(client),
                         json={"client_id": client, "message": question, "session_id": session})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    events = [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")]
    assert events[0]["type"] == "progress"
    assert [e["type"] for e in events[-2:]] == ["answer", "done"], events[-1]
    return events[-2]["answer"]


def test_stream_campaign_and_device_comparison():
    client = CLIENTS[0]
    d = get_date_context(client)
    question = (f"Compare Search CPA from {d['old_start']} to {d['old_end']} "
                f"with {d['new_start']} to {d['new_end']}. "
                "Analyze campaign and device contributions.")
    with TestClient(app) as http:
        answer = ask(http, client, question)
    assert "Campaign drivers" in answer and "Device drivers" in answer
    assert "Passed checks: 3" in answer and "Failed checks: 0" in answer
    assert "keyword_analysis" not in answer and "compare_website" not in answer


def test_counting_followup_and_draft():
    question = "Was the increase caused by the conversion counting change on Tuesday?"
    with TestClient(app) as http:
        ask(http, "globex", CPA)
        answer = ask(http, "globex", question)
        assert "Cannot be determined" in answer
        assert "globex-chg-0008" in answer and "globex-chg-0009" in answer
        assert "MANY_PER_CLICK" in answer and "ONE_PER_CLICK" in answer
        assert "215.56" in answer and "157.68" in answer
        assert "2026-11-23" in answer and "2026-12-06" in answer
        assert "Campaign drivers" not in answer
        preview = ask(http, "globex", REPORT)
        assert "Draft saved" in preview and "counting" in preview
        saved = reports.list_reports("globex")[0]
        content = reports.get_report("globex", saved["report_id"])["content"]
        assert "Exact source IDs" in content and "Cannot be determined" in content
        wrong_day = ask(http, "globex", question.replace("Tuesday", "Wednesday"))
        assert "No matching" in wrong_day and "globex-chg-0008" not in wrong_day
        fresh = ask(http, "globex", question, session="fresh")
        assert "which metric" in fresh.lower() and "globex-chg-0008" not in fresh


@pytest.mark.parametrize("client", CLIENTS)
def test_investigation_and_report(client):
    with TestClient(app) as http:
        answer = ask(http, client, CPA)
        assert "Executive summary" in answer and "FAILED" not in answer
        assert "Conversion cross-check" in answer and "Unexplained remainder" in answer
        assert "Campaign drivers" in answer and "Device drivers" in answer
        assert "Draft saved" in ask(http, client, REPORT)
        saved = reports.list_reports(client)[0]
        result = reports.get_report(client, saved["report_id"])
        assert answer in result["content"]
        draft = reports.DB_PATH.parent / "drafts" / (saved["report_id"] + ".md")
        assert answer in draft.read_text(encoding="utf8")
        assert "Exact source IDs" in result["content"]
        for other in set(CLIENTS) - {client}:
            assert http.get("/reports/" + saved["report_id"], headers=headers(other)).status_code == 404
            assert http.get("/chat/history?session_id=shared", headers=headers(other)).json() == []
            refused = http.post("/chat", headers=headers(other),
                                json={"client_id": client, "message": CPA, "session_id": "shared"})
            assert refused.status_code == 403
            assert "cannot access" in ask(http, other, f"Show {client} campaign data", session=client)
            with pytest.raises(PermissionError):
                loader.load_data(other, client, "ads_campaign_daily.json")


@pytest.mark.parametrize("client", CLIENTS)
def test_pages_and_share(client):
    d = get_date_context(client)
    args = client, client, d["new_start"], d["new_end"]
    rows = [r for r in get_landing_pages(*args)
            if (r["session_source"], r["session_medium"]) == ("google", "cpc")]
    with TestClient(app) as http:
        pages = ask(http, client, PAGES)
        assert "keyword_analysis" not in pages and "Previous period" not in pages
        assert "ga4_landing_page.json" in pages and "ga4_source_medium.json" not in pages
        for page in {r["landing_page"] for r in rows}:
            subset = [r for r in rows if r["landing_page"] == page]
            values = [fsum(r[k] for r in subset) for k in ("sessions", "key_event_conversions", "purchase_revenue")]
            assert f"| {page} / google / cpc | " + " | ".join(f"{v:,.2f}" for v in values) in pages
        assert all(r["row_id"] in pages for r in rows)
        answer = ask(http, client, SHARE)
        search = [r for r in get_campaign_metrics(*args) if r["campaign_type"] == "SEARCH"]
        numerator = fsum(r["cost"] for r in search if r["device"] == "DESKTOP")
        denominator = fsum(r["cost"] for r in search)
        assert f"{100 * numerator / denominator:.2f}%" in answer
        assert "CPA contribution" not in answer and "Previous period" not in answer
        assert all(r["row_id"] in answer for r in search)
        assert "Contribution to overall Search CPA" in ask(http, client, "Focus only on desktop contribution")


def test_scope_and_tampering():
    client = CLIENTS[0]
    tools = {t.name: t for t in build_tools(client)}
    args = {k: v for k, v in get_date_context(client).items() if k.startswith(("old_", "new_"))}
    data = tools["compare_website"].invoke(args)
    messages = [HumanMessage(content=PAGES),
                AIMessage(content="", tool_calls=[dict(name="compare_website", args=args, id="x")]),
                ToolMessage(content=json.dumps(data), name="compare_website", tool_call_id="x")]
    assert not guard_response(client, messages)["allowed"]
    assert not check_completeness(messages, build_plan(messages))["complete"]
    for name, keys in [("contributions", ["total_spend_effect", "total_conversion_effect"]),
                       ("compare_website", ["source", "previous_period", "filters", "status"])]:
        for key in keys:
            data = tools[name].invoke(args)
            data[key] = data[key] + 999 if isinstance(data[key], float) else "incorrect"
            assert verify_tool_result(client, name, args, data)["status"] == "failed"
    plan = build_plan([HumanMessage(content=SHARE)], client)
    a, b = plan["ranges"][0]
    params = dict(plan["group_args"], start_date=a, end_date=b)
    data = tools["grouped_metrics"].invoke(params)
    data["groups"][0]["metrics"]["share_percent"] += 1
    assert verify_tool_result(client, "grouped_metrics", params, data)["status"] == "failed"


def test_redirect(monkeypatch):
    client = CLIENTS[0]
    entered, release = Event(), Event()
    original = graph.build_plan

    def delayed(messages, *args):
        if messages[-1].content == CPA:
            entered.set()
            assert release.wait(10)
        return original(messages, *args)

    monkeypatch.setattr(graph, "build_plan", delayed)
    with ThreadPoolExecutor() as pool:
        first = pool.submit(list, store.stream_chat(client, "redirect", CPA))
        assert entered.wait(10)
        second = store.stream_chat(client, "redirect", "Actually focus only on desktop")
        assert "Redirect" in next(second)["message"]
        release.set()
        assert "interrupted" in first.result(timeout=10)[-2]["answer"]
        assert "Desktop performance" in list(second)[-2]["answer"]
    assert not store.sessions


def test_restart():
    client = CLIENTS[0]
    d = get_date_context(client)
    question = f"Show GA4 landing pages from {d['old_start']} to {d['old_end']}"
    code = ("from app.memory import store; from pathlib import Path; "
            f"store.DB_PATH=Path({str(store.DB_PATH)!r}); "
            f"store.chat({client!r}, 'restart', {question!r})")
    subprocess.run([sys.executable, "-B", "-c", code], check=True, timeout=30,
                   env={**os.environ, "PYTHON_DOTENV_DISABLED": "1"})
    answer = store.chat(client, "restart", "Now show GA4 by source/medium")
    assert d["old_start"] in answer and d["new_start"] not in answer


def test_alternate_directory(tmp_path, monkeypatch):
    root = tmp_path / "alternate"
    client = "new_tenant"
    folder = root / client
    folder.mkdir(parents=True)
    for filename in loader.ALLOWED_FILES:
        data = loader.load_data(CLIENTS[0], CLIENTS[0], filename)
        data["client_id"] = client
        if filename == "ga4_landing_page.json":
            for row in data["rows"]:
                row["landing_page"] = "/dynamic"
        (folder / filename).write_text(json.dumps(data), encoding="utf8")
    subprocess.run(
        [sys.executable, "-B", "-c",
         "from app.config import get_available_clients; "
         "from app.data.date_context import get_date_context; "
         f"assert get_available_clients() == {{{client!r}}}; "
         f"assert get_date_context({client!r})['client_id'] == {client!r}"],
        env={**os.environ, "FIXTURES_DIR": str(root), "PYTHON_DOTENV_DISABLED": "1"},
        check=True, timeout=15,
    )
    monkeypatch.setattr(config, "DATA_DIR", root)
    monkeypatch.setattr(loader, "DATA_DIR", root)
    assert config.get_available_clients() == {client}
    with TestClient(app) as http:
        assert "/dynamic" in ask(http, client, PAGES)
        assert "Executive summary" in ask(http, client, CPA)
    file = folder / "ga4_landing_page.json"
    data = json.loads(file.read_text())
    data["ga4_property"] = "wrong"
    file.write_text(json.dumps(data))
    with pytest.raises(PermissionError):
        loader.load_data(client, client, file.name)


def test_followups_and_missing_data():
    client = CLIENTS[0]
    with TestClient(app) as http:
        assert "complete a verified" in ask(http, client, REPORT)
        assert "Executive summary" in ask(http, client, CPA)
        assert "bidding" in ask(http, client, "Was it the bidding change on Tuesday?").lower()
        assert "Spend share" in ask(http, client, SHARE)
        assert "Spend share" in ask(http, client, "What share of Search spend did desktop contribute?")
        mobile = ask(http, client, "What about mobile?")
        assert "Spend share" in mobile and "MOBILE" in mobile and "SEARCH" in mobile
        assert "INSUFFICIENT DATA" in ask(http, client, "GA4 landing page /nonexistent-test-path last week")
        d = get_date_context(client)
        repeated = f"{d['new_start']} to {d['new_end']}"
        assert "distinct" in ask(http, client, f"Compare GA4 {repeated} vs {repeated}")
        assert "Campaign type" in ask(http, client, "What was Search CPA last week?")
        assert "Previous period" in ask(http, client, "Compare Search CPA last week vs previous week")
        comparison = ask(http, client, "Compare GA4 landing pages last week against the week before")
        assert d["old_start"] in comparison and d["new_start"] in comparison
        for dimension in ("campaign", "keyword", "device"):
            response = ask(http, client, f"Show Search {dimension} metrics last week")
            assert "Clicks" in response and "Impressions" in response and "FAILED" not in response


def test_rate_limit_and_errors(monkeypatch):
    from collections import deque
    from app.agent import llm
    from unittest.mock import Mock
    monkeypatch.setattr(llm, "_requests", deque())
    model = Mock()
    for _ in range(10):
        llm.invoke_model(model, [])
    with pytest.raises(llm.ModelBusy):
        llm.invoke_model(model, [])
    assert model.invoke.call_count == 10
    with TestClient(app) as http:
        assert http.get("/auth/verify").status_code == 401
        assert http.get("/chat/history?session_id=bad:id", headers=headers(CLIENTS[0])).status_code == 400
        assert http.post("/chat", headers=headers(CLIENTS[0]), json={}).status_code == 422


def test_explicit_period_and_sources():
    from datetime import date

    client = CLIENTS[0]
    d = get_date_context(client)
    start, end = (date.fromisoformat(d[k]) for k in ("new_start", "new_end"))
    question = f"GA4 landing pages for google / cpc from {start:%B %d} to {end:%B %d, %Y}"
    with TestClient(app) as http:
        answer = ask(http, client, question)
        assert f"{start} to {end}" in answer
        assert "google / cpc" in answer and "Previous period" not in answer
        assert "organic" not in answer
        sources = ask(http, client, "GA4 by source/medium last week")
        assert "google / cpc" in sources and "google / organic" in sources


def test_error_response_hides_internal_details(monkeypatch):
    def fail(*args):
        raise RuntimeError("private failure detail")

    monkeypatch.setattr("app.main.stream_chat", fail)
    with TestClient(app) as http:
        response = http.post("/chat", headers=headers(CLIENTS[0]),
                             json={"session_id": "error", "message": SHARE})
        assert "private failure detail" not in response.text
        assert json.loads(response.text[6:])["type"] == "error"
