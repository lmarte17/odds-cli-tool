from __future__ import annotations

import json

import httpx
import respx
from typer.testing import CliRunner

from odds_cli.cli import app
from odds_cli.runtime import normalize_service_base_url

runner = CliRunner()


def test_normalize_service_base_url_accepts_root_url() -> None:
    assert normalize_service_base_url("http://localhost:8000") == "http://localhost:8000/api"


def test_normalize_service_base_url_keeps_api_path() -> None:
    assert (
        normalize_service_base_url("https://example.com/custom/api")
        == "https://example.com/custom/api"
    )


@respx.mock
def test_sports_command_outputs_json() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["all"] == "true"
        return httpx.Response(
            200,
            json={
                "sports": [
                    {
                        "key": "basketball_nba",
                        "title": "NBA",
                        "group": "Basketball",
                        "description": "US Basketball",
                        "active": True,
                        "has_outrights": False,
                    }
                ]
            },
        )

    respx.get("http://localhost:8000/api/sports").mock(side_effect=handler)

    result = runner.invoke(
        app,
        ["sports", "--all"],
        env={"ODDS_API_BASE_URL": "http://localhost:8000"},
    )

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["sports"][0]["key"] == "basketball_nba"
    assert payload["sports"][0]["description"] == "US Basketball"


@respx.mock
def test_featured_odds_serializes_multi_value_filters() -> None:
    captured: dict[str, str] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["markets"] = request.url.params["markets"]
        captured["regions"] = request.url.params["regions"]
        captured["bookmakers"] = request.url.params["bookmakers"]
        captured["oddsFormat"] = request.url.params["oddsFormat"]
        captured["dateFormat"] = request.url.params["dateFormat"]
        captured["includeRotationNumbers"] = request.url.params["includeRotationNumbers"]
        return httpx.Response(200, json={"data": []})

    respx.get("http://localhost:8000/api/americanfootball_nfl/odds").mock(side_effect=handler)

    result = runner.invoke(
        app,
        [
            "featured-odds",
            "americanfootball_nfl",
            "--market",
            "h2h",
            "--market",
            "spreads",
            "--region",
            "us",
            "--region",
            "uk",
            "--bookmaker",
            "fanduel",
            "--odds-format",
            "decimal",
            "--date-format",
            "unix",
            "--include-rotation-numbers",
        ],
        env={"ODDS_API_BASE_URL": "http://localhost:8000"},
    )

    assert result.exit_code == 0
    assert captured == {
        "markets": "h2h,spreads",
        "regions": "us,uk",
        "bookmakers": "fanduel",
        "oddsFormat": "decimal",
        "dateFormat": "unix",
        "includeRotationNumbers": "true",
    }


@respx.mock
def test_event_markets_command_hits_service() -> None:
    respx.get("http://localhost:8000/api/basketball_nba/events/12345678901234567890123456789012/markets").mock(
        return_value=httpx.Response(
            200,
            json={"markets": [{"bookmaker_key": "fanduel", "markets": ["player_points"]}]},
        )
    )

    result = runner.invoke(
        app,
        [
            "event-markets",
            "basketball_nba",
            "12345678901234567890123456789012",
            "--region",
            "us",
        ],
        env={"ODDS_API_BASE_URL": "http://localhost:8000"},
    )

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["markets"][0]["markets"] == ["player_points"]


@respx.mock
def test_sports_command_can_render_table() -> None:
    respx.get("http://localhost:8000/api/sports").mock(
        return_value=httpx.Response(
            200,
            json={
                "sports": [
                    {
                        "key": "basketball_nba",
                        "title": "NBA",
                        "group": "Basketball",
                        "active": True,
                        "has_outrights": False,
                    }
                ]
            },
        )
    )

    result = runner.invoke(
        app,
        ["sports", "--output", "table"],
        env={"ODDS_API_BASE_URL": "http://localhost:8000"},
    )

    assert result.exit_code == 0
    assert "basketball_nba" in result.stdout
    assert '"sports"' not in result.stdout


@respx.mock
def test_non_json_error_response_surfaces_http_status() -> None:
    respx.get("http://localhost:8000/api/historical/basketball_nba/events").mock(
        return_value=httpx.Response(500, text="Internal Server Error")
    )

    result = runner.invoke(
        app,
        [
            "historical-events",
            "basketball_nba",
            "--date",
            "2025-11-01T18:00:00Z",
        ],
        env={"ODDS_API_BASE_URL": "http://localhost:8000"},
    )

    assert result.exit_code == 3
    assert "HTTP 500" in result.output
    assert "Internal Server Error" in result.output
