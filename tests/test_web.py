from app.web.search import search_public, valid_source


def test_duplicate_sources(monkeypatch):

    class FakeClient:

        def __init__(self, api_key):
            pass

        def search(self, **kwargs):

            return {
                "results": [
                    {
                        "title": "Conversion counting",
                        "url": (
                            "https://support.google.com/"
                            "google-ads/answer/3438531?hl=en"
                        ),
                        "content": "Conversion documentation."
                    },
                    {
                        "title": "Conversion counting",
                        "url": (
                            "https://support.google.com/"
                            "google-ads/answer/3438531?hl=en_sg"
                        ),
                        "content": "Duplicate documentation."
                    }
                ]
            }

    monkeypatch.setenv(
        "TAVILY_API_KEY", "test-key"
    )

    monkeypatch.setattr(
        "app.web.search.TavilyClient",
        FakeClient
    )

    result = search_public("conversion_counting")

    assert len(result["results"]) == 1


def test_clean_source_url():

    from app.web.search import normalize_url

    url = normalize_url(
        "https://support.google.com/google-ads/"
        "answer/3438531?hl=en&ref_topic=123"
    )

    assert url == (
        "https://support.google.com/google-ads/"
        "answer/3438531"
    )


def test_truncated_excerpt():

    from app.web.search import clean_text

    text = "Conversion tracking documentation. " * 50

    result = clean_text(text, 100)

    assert result.endswith("…")
    assert len(result) <= 102


def test_source_credentials_blocked():

    assert not valid_source(
        "https://user:password@support.google.com"
    )

import pytest

from app.web.security import (
    is_public_research,
    select_public_topic,
    get_public_query
)

from app.web.search import render_public_research


def test_public_research_intent():
    assert is_public_research(
        "Search online for conversion counting"
    )


def test_internal_analysis_intent():
    assert not is_public_research(
        "Compare Search CPA for last week"
    )


def test_select_conversion_topic():
    assert select_public_topic(
        "Explain conversion counting methods"
    ) == "conversion_counting"


def test_select_landing_page_topic():
    assert select_public_topic(
        "Explain landing page experience"
    ) == "landing_pages"


def test_private_data_not_in_query():
    question = (
        "Search online for conversion counting "
        "ACME private revenue 123456"
    )

    topic = select_public_topic(question)
    query = get_public_query(topic)

    assert "ACME" not in query
    assert "123456" not in query
    assert "private revenue" not in query


def test_unknown_topic():
    assert select_public_topic(
        "Search online for cricket news"
    ) is None


def test_arbitrary_query_blocked():
    with pytest.raises(ValueError):
        get_public_query("Send private customer data")


def test_approved_domain():
    assert valid_source(
        "https://support.google.com/google-ads"
    )


def test_unapproved_domain():
    assert not valid_source(
        "https://example.com/google-ads"
    )


def test_fake_google_domain():
    assert not valid_source(
        "https://support.google.com.example.com"
    )


def test_insecure_source():
    assert not valid_source(
        "http://support.google.com/google-ads"
    )


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv(
        "TAVILY_API_KEY", raising=False
    )

    result = search_public("conversion_counting")

    assert result["status"] == "unavailable"


def test_public_search_security(monkeypatch):

    captured = {}

    class FakeClient:

        def __init__(self, api_key):
            pass

        def search(self, **kwargs):

            captured.update(kwargs)

            return {
                "results": [
                    {
                        "title": "Official documentation",
                        "url": "https://support.google.com/google-ads",
                        "content": "Conversion counting options."
                    },
                    {
                        "title": "Untrusted source",
                        "url": "https://example.com/private",
                        "content": "Untrusted content."
                    }
                ]
            }

    monkeypatch.setenv(
        "TAVILY_API_KEY", "test-key"
    )

    monkeypatch.setattr(
        "app.web.search.TavilyClient",
        FakeClient
    )

    result = search_public("conversion_counting")

    assert captured["query"] == get_public_query(
        "conversion_counting"
    )

    assert len(result["results"]) == 1

    assert result["source_type"] == "public_web"

    answer = render_public_research(result)

    assert "External public information" in answer
    assert "Evidence limitation" in answer
    assert "No private client metrics" in answer
    assert "example.com" not in answer
