from __future__ import annotations

import json
import sys
from typing import Any, Iterable

from rich.console import Console
from rich.table import Table

from .client import ApiResult

console = Console(color_system=None, highlight=False)


def emit_result(
    *,
    result: ApiResult,
    output: str,
    envelope: bool,
    command_name: str,
) -> None:
    if output == "json":
        payload = build_json_payload(result=result, envelope=envelope)
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return

    render_table(result=result, envelope=envelope, command_name=command_name)


def build_json_payload(*, result: ApiResult, envelope: bool) -> Any:
    if not envelope:
        return result.body

    return {
        "ok": True,
        "status_code": result.status_code,
        "request_url": result.request_url,
        "quota": result.quota,
        "body": result.body,
    }


def render_table(*, result: ApiResult, envelope: bool, command_name: str) -> None:
    if envelope:
        console.print(f"Request URL: {result.request_url}")
        if result.quota:
            console.print(
                "Quota: "
                + ", ".join(f"{key}={value}" for key, value in result.quota.items())
            )
        console.print()

    body = result.body
    if command_name == "health":
        table = Table(title="Health")
        table.add_column("status")
        table.add_row(str(body.get("status", "")))
        console.print(table)
        return

    if command_name == "sports":
        rows = body.get("sports", [])
        table = Table(title="Sports")
        for name in ("key", "title", "group", "active", "has_outrights", "description"):
            table.add_column(name)
        for sport in rows:
            table.add_row(
                str(sport.get("key", "")),
                str(sport.get("title", "")),
                str(sport.get("group", "")),
                str(sport.get("active", "")),
                str(sport.get("has_outrights", "")),
                str(sport.get("description", "")),
            )
        console.print(table)
        return

    if command_name == "participants":
        rows = body.get("participants", [])
        table = Table(title="Participants")
        table.add_column("participant")
        for participant in rows:
            if isinstance(participant, dict):
                label = (
                    participant.get("name")
                    or participant.get("full_name")
                    or participant.get("id")
                    or json.dumps(participant)
                )
            else:
                label = str(participant)
            table.add_row(str(label))
        console.print(table)
        return

    if command_name in {"events", "historical-events"}:
        if command_name == "historical-events":
            _print_snapshot_meta(body)
            rows = body.get("data", [])
            title = "Historical Events"
        else:
            rows = body.get("events", [])
            title = "Events"
        table = Table(title=title)
        for name in (
            "id",
            "commence_time",
            "home_team",
            "away_team",
            "home_rotation",
            "away_rotation",
            "completed",
        ):
            table.add_column(name)
        for event in rows:
            table.add_row(
                str(event.get("id", "")),
                str(event.get("commence_time", "")),
                str(event.get("home_team", "")),
                str(event.get("away_team", "")),
                str(event.get("home_rotation", "")),
                str(event.get("away_rotation", "")),
                str(event.get("completed", "")),
            )
        console.print(table)
        return

    if command_name == "event-markets":
        rows = body.get("markets", [])
        table = Table(title="Event Markets")
        table.add_column("bookmaker")
        table.add_column("markets")
        for item in rows:
            if isinstance(item, dict):
                bookmaker = str(
                    item.get("bookmaker_key")
                    or item.get("key")
                    or item.get("title")
                    or ""
                )
                markets = item.get("markets", [])
                table.add_row(bookmaker, _market_preview([str(value) for value in markets]))
            else:
                table.add_row("", str(item))
        console.print(table)
        return

    if command_name == "scores":
        rows = body.get("data", [])
        table = Table(title="Scores")
        for name in (
            "id",
            "commence_time",
            "matchup",
            "home_rotation",
            "away_rotation",
            "completed",
            "score",
            "last_update",
        ):
            table.add_column(name)
        for event in rows:
            table.add_row(
                str(event.get("id", "")),
                str(event.get("commence_time", "")),
                _matchup(event),
                str(event.get("home_rotation", "")),
                str(event.get("away_rotation", "")),
                str(event.get("completed", "")),
                _score_summary(event.get("scores", [])),
                str(event.get("last_update", "")),
            )
        console.print(table)
        return

    if command_name in {"featured-odds", "event-odds", "historical-odds", "historical-event-odds"}:
        rows = _odds_rows(command_name, body)
        if command_name.startswith("historical"):
            _print_snapshot_meta(body)
        table = Table(title="Odds Summary")
        for name in ("id", "commence_time", "matchup", "bookmakers", "markets"):
            table.add_column(name)
        for row in rows:
            table.add_row(*row)
        console.print(table)
        return

    console.print_json(json.dumps(body))


def _print_snapshot_meta(body: dict[str, Any]) -> None:
    console.print(f"Snapshot: {body.get('timestamp', '')}")
    console.print(f"Previous: {body.get('previous_timestamp', '')}")
    console.print(f"Next: {body.get('next_timestamp', '')}")
    console.print()


def _matchup(event: dict[str, Any]) -> str:
    home = str(event.get("home_team", ""))
    away = str(event.get("away_team", ""))
    if home and away:
        return f"{away} at {home}"
    return home or away


def _score_summary(scores: Iterable[dict[str, Any]]) -> str:
    pairs = []
    for item in scores:
        name = str(item.get("name", ""))
        score = str(item.get("score", ""))
        if name or score:
            pairs.append(f"{name}={score}")
    return ", ".join(pairs)


def _odds_rows(command_name: str, body: dict[str, Any]) -> list[tuple[str, str, str, str, str]]:
    if command_name == "historical-event-odds":
        raw_events = [body.get("data", {})]
    elif command_name == "event-odds":
        raw_events = body.get("data", [])
    else:
        raw_events = body.get("data", [])

    rows: list[tuple[str, str, str, str, str]] = []
    for event in raw_events:
        if not isinstance(event, dict):
            continue
        bookmakers = event.get("bookmakers", [])
        market_keys = sorted(
            {
                str(market.get("key", ""))
                for bookmaker in bookmakers
                if isinstance(bookmaker, dict)
                for market in bookmaker.get("markets", [])
                if isinstance(market, dict) and market.get("key")
            }
        )
        rows.append(
            (
                str(event.get("id", "")),
                str(event.get("commence_time", "")),
                _matchup(event),
                str(len(bookmakers)),
                _market_preview(market_keys),
            )
        )
    return rows


def _market_preview(market_keys: list[str]) -> str:
    if not market_keys:
        return ""
    preview = ", ".join(market_keys[:4])
    if len(market_keys) > 4:
        return f"{preview} +{len(market_keys) - 4}"
    return preview
