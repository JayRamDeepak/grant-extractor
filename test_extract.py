from datetime import date
from types import SimpleNamespace
from unittest.mock import MagicMock

import ollama
import pytest
from pydantic import ValidationError

import cli
from extract import ExtractionError, GrantDetails, extract_grant


def fake_client(text="", done_reason="stop"):
    client = MagicMock()
    client.chat.return_value = SimpleNamespace(
        done_reason=done_reason, message=SimpleNamespace(content=text)
    )
    return client


def test_model_accepts_missing_values():
    grant = GrantDetails(grant_date=None, shares=None, vesting=None)
    assert grant.shares is None


def test_model_rejects_bad_date():
    with pytest.raises(ValidationError):
        GrantDetails(grant_date="soon", shares=1, vesting=None)


def test_extract_success():
    client = fake_client('{"grant_date": "2026-01-15", "shares": 1200, "vesting": null}')
    assert extract_grant("text", client).grant_date == date(2026, 1, 15)


def test_empty_input_makes_no_call():
    client = fake_client()
    with pytest.raises(ValueError):
        extract_grant("   ", client)
    client.chat.assert_not_called()


def test_truncated_reply():
    with pytest.raises(ExtractionError, match="length"):
        extract_grant("text", fake_client('{"grant_date":', "length"))


@pytest.mark.parametrize(
    "error, message",
    [
        (ConnectionError("x"), "not running"),
        (ollama.ResponseError("x", 404), "ollama pull"),
        (ollama.ResponseError("x", 500), "Ollama error 500"),
    ],
)
def test_cli_fails_politely(monkeypatch, capsys, error, message):
    monkeypatch.setattr(cli, "extract_grant", MagicMock(side_effect=error))
    assert cli.main(["some text"]) == 1
    assert message in capsys.readouterr().err


def test_cli_empty_input(capsys):
    assert cli.main(["  "]) == 1
    assert "No input" in capsys.readouterr().err
