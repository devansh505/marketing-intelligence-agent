
from unittest.mock import patch

from app.data.date_context import (
    get_date_context,
    build_date_instruction
)


def test_globex_dates():

    data = get_date_context("globex")

    assert data["old_start"] == "2026-11-23"
    assert data["old_end"] == "2026-11-29"
    assert data["new_start"] == "2026-11-30"
    assert data["new_end"] == "2026-12-06"


def test_all_clients():

    for client in [
        "acme",
        "globex",
        "initech"
    ]:

        data = get_date_context(client)

        assert data["client_id"] == client
        assert data["comparison_available"]


def test_alternative_dataset():

    metadata = {
        "client_id": "demo",
        "data_start": "2025-01-01",
        "data_end": "2025-03-19"
    }

    with patch(
        "app.data.date_context.load_data",
        return_value=metadata
    ):

        data = get_date_context("demo")

        assert data["new_start"] == "2025-03-10"
        assert data["new_end"] == "2025-03-16"
        assert data["old_start"] == "2025-03-03"
        assert data["old_end"] == "2025-03-09"


def test_insufficient_dates():

    metadata = {
        "client_id": "demo",
        "data_start": "2025-03-14",
        "data_end": "2025-03-16"
    }

    with patch(
        "app.data.date_context.load_data",
        return_value=metadata
    ):

        data = get_date_context("demo")

        assert not data["comparison_available"]


def test_date_instruction():

    instruction = build_date_instruction(
        "globex"
    )

    assert "2026-11-30" in instruction
    assert "2026-12-06" in instruction
    assert "2026-11-23" in instruction
    assert "2026-11-29" in instruction
