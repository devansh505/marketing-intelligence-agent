import pytest
from app.data.loader import load_data


def test_acme_access():
    data = load_data(
        "acme", "acme", "ads_campaign_daily.json"
    )
    assert data


def test_globex_access():
    data = load_data(
        "globex", "globex", "ads_campaign_daily.json"
    )
    assert data


def test_cross_client():
    with pytest.raises(PermissionError):
        load_data(
            "acme", "globex", "ads_campaign_daily.json"
        )


def test_reverse_cross_client():
    with pytest.raises(PermissionError):
        load_data(
            "globex", "acme", "ads_campaign_daily.json"
        )


def test_path_traversal():
    with pytest.raises(PermissionError):
        load_data("acme", "acme", "../../.env")


def test_invalid_client():
    with pytest.raises(PermissionError):
        load_data("../acme", "../acme", "meta.json")


def test_unauthorized_file():
    with pytest.raises(PermissionError):
        load_data("acme", "acme", "secret.json")