
import pytest

from app.reports import store

from fastapi.testclient import TestClient

from app.main import app
from app.security.auth import get_current_client


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):

    monkeypatch.setattr(
        store,
        "DB_PATH",
        tmp_path / "reports.db"
    )


@pytest.fixture
def api_client():

    with TestClient(app) as client:

        yield client

    app.dependency_overrides.clear()


def create_sample():

    return store.save_report(
        "globex",
        "test-session",
        "CPA Investigation",
        "Verified sample investigation"
    )


def test_save_report():

    report = create_sample()

    assert report["client_id"] == "globex"
    assert report["status"] == "draft"
    assert report["report_id"]


def test_report_persistence():

    report = create_sample()

    saved = store.get_report(
        "globex",
        report["report_id"]
    )

    assert saved["title"] == "CPA Investigation"

    assert saved["content"] == (
        "Verified sample investigation"
    )


def test_list_reports():

    create_sample()

    reports = store.list_reports("globex")

    assert len(reports) == 1


def test_cross_client_list():

    create_sample()

    reports = store.list_reports("acme")

    assert reports == []


def test_cross_client_report():

    report = create_sample()

    with pytest.raises(FileNotFoundError):

        store.get_report(
            "acme",
            report["report_id"]
        )


def test_empty_title():

    with pytest.raises(ValueError):

        store.save_report(
            "globex",
            "test-session",
            "",
            "Sample content"
        )


def test_empty_content():

    with pytest.raises(ValueError):

        store.save_report(
            "globex",
            "test-session",
            "Sample report",
            ""
        )


def test_missing_report():

    with pytest.raises(FileNotFoundError):

        store.get_report(
            "globex",
            "invalid-report-id"
        )


def test_unauthenticated_reports(api_client):

    response = api_client.get("/reports")

    assert response.status_code == 401


def test_report_download(api_client):

    report = create_sample()

    app.dependency_overrides[
        get_current_client
    ] = lambda: "globex"

    response = api_client.get(
        f"/reports/{report['report_id']}/download"
    )

    assert response.status_code == 200

    assert "CPA Investigation" in response.text

    assert "attachment" in response.headers[
        "content-disposition"
    ]


def test_cross_client_download(api_client):

    report = create_sample()

    app.dependency_overrides[
        get_current_client
    ] = lambda: "acme"

    response = api_client.get(
        f"/reports/{report['report_id']}/download"
    )

    assert response.status_code == 404


def test_create_report_endpoint(
    api_client,
    monkeypatch
):

    app.dependency_overrides[
        get_current_client
    ] = lambda: "globex"

    monkeypatch.setattr(
        "app.reports.routes.get_investigation_response",
        lambda client, session: "Verified sample"
    )

    response = api_client.post(
        "/reports",
        json={
            "session_id": "test-session",
            "title": "Test report"
        }
    )

    assert response.status_code == 201
    assert response.json()["client_id"] == "globex"
