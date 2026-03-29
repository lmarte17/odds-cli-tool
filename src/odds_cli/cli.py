from __future__ import annotations

from collections.abc import Sequence
from typing import Annotated, Any

from dotenv import load_dotenv
import typer

from .client import OddsApiClient
from .errors import OddsCliError, UsageError
from .output import emit_result
from .runtime import build_runtime

app = typer.Typer(
    no_args_is_help=True,
    add_completion=False,
    help="Agent-friendly CLI for the Odds Service API.",
)

BaseUrlOption = Annotated[
    str | None,
    typer.Option(
        "--base-url",
        envvar="ODDS_API_BASE_URL",
        help="Service root URL or /api URL.",
    ),
]
TimeoutOption = Annotated[
    float,
    typer.Option(
        "--timeout",
        envvar="ODDS_CLI_TIMEOUT",
        help="Request timeout in seconds.",
        min=0.1,
    ),
]
OutputOption = Annotated[
    str,
    typer.Option(
        "--output",
        envvar="ODDS_CLI_OUTPUT",
        help="Output format: json or table.",
    ),
]
EnvelopeOption = Annotated[
    bool,
    typer.Option(
        "--envelope/--no-envelope",
        help="Wrap the response with request metadata and quota headers.",
    ),
]

SportArgument = Annotated[
    str,
    typer.Argument(help="Sport key, for example basketball_nba."),
]
EventIdArgument = Annotated[
    str,
    typer.Argument(help="Event ID from the events endpoint."),
]
ListHelp = "Repeat the flag or pass comma-separated values."


@app.command("health")
def health(
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """Check whether the service is reachable."""

    _dispatch(
        command_name="health",
        path="health",
        params={},
        base_url=base_url,
        timeout=timeout,
        output=output,
        envelope=envelope,
    )


@app.command("sports")
def sports(
    all: Annotated[
        bool,
        typer.Option("--all/--in-season", help="Include out-of-season sports too."),
    ] = False,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """List sports exposed by the service."""

    _dispatch(
        command_name="sports",
        path="sports",
        params={"all": all},
        base_url=base_url,
        timeout=timeout,
        output=output,
        envelope=envelope,
    )


@app.command("events")
def events(
    sport: SportArgument,
    date_format: Annotated[
        str | None,
        typer.Option("--date-format", help="Timestamp format: iso or unix."),
    ] = None,
    event_ids: Annotated[
        list[str] | None,
        typer.Option("--event-id", help=f"Event ID filter. {ListHelp}"),
    ] = None,
    commence_time_from: Annotated[
        str | None,
        typer.Option("--commence-time-from", help="ISO 8601 lower bound."),
    ] = None,
    commence_time_to: Annotated[
        str | None,
        typer.Option("--commence-time-to", help="ISO 8601 upper bound."),
    ] = None,
    include_rotation_numbers: Annotated[
        bool | None,
        typer.Option(
            "--include-rotation-numbers/--no-include-rotation-numbers",
            help="Include home and away rotation numbers when available.",
        ),
    ] = None,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """List events for a sport."""

    _dispatch(
        command_name="events",
        path=f"{sport}/events",
        params={
            "dateFormat": date_format,
            "eventIds": _split_csv_values(event_ids),
            "commenceTimeFrom": commence_time_from,
            "commenceTimeTo": commence_time_to,
            "includeRotationNumbers": include_rotation_numbers,
        },
        base_url=base_url,
        timeout=timeout,
        output=output,
        envelope=envelope,
    )


@app.command("featured-odds")
def featured_odds(
    sport: SportArgument,
    markets: Annotated[
        list[str] | None,
        typer.Option("--market", "-m", help=f"Market key filter. {ListHelp}"),
    ] = None,
    regions: Annotated[
        list[str] | None,
        typer.Option("--region", "-r", help=f"Region filter. {ListHelp}"),
    ] = None,
    bookmakers: Annotated[
        list[str] | None,
        typer.Option("--bookmaker", "-b", help=f"Bookmaker filter. {ListHelp}"),
    ] = None,
    event_ids: Annotated[
        list[str] | None,
        typer.Option("--event-id", help=f"Event ID filter. {ListHelp}"),
    ] = None,
    commence_time_from: Annotated[
        str | None,
        typer.Option("--commence-time-from", help="ISO 8601 lower bound."),
    ] = None,
    commence_time_to: Annotated[
        str | None,
        typer.Option("--commence-time-to", help="ISO 8601 upper bound."),
    ] = None,
    odds_format: Annotated[
        str | None,
        typer.Option("--odds-format", help="Odds format: american or decimal."),
    ] = None,
    date_format: Annotated[
        str | None,
        typer.Option("--date-format", help="Timestamp format: iso or unix."),
    ] = None,
    include_links: Annotated[
        bool | None,
        typer.Option("--include-links/--no-include-links", help="Include book links."),
    ] = None,
    include_sids: Annotated[
        bool | None,
        typer.Option("--include-sids/--no-include-sids", help="Include sportsbook IDs."),
    ] = None,
    include_bet_limits: Annotated[
        bool | None,
        typer.Option(
            "--include-bet-limits/--no-include-bet-limits",
            help="Include bet limits when supported.",
        ),
    ] = None,
    include_rotation_numbers: Annotated[
        bool | None,
        typer.Option(
            "--include-rotation-numbers/--no-include-rotation-numbers",
            help="Include home and away rotation numbers when available.",
        ),
    ] = None,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """Fetch featured markets across multiple events."""

    def action() -> None:
        _dispatch(
            command_name="featured-odds",
            path=f"{sport}/odds",
            params={
                "markets": _split_csv_values(markets),
                "regions": _split_csv_values(regions),
                "bookmakers": _split_csv_values(bookmakers),
                "eventIds": _split_csv_values(event_ids),
                "commenceTimeFrom": commence_time_from,
                "commenceTimeTo": commence_time_to,
                "oddsFormat": odds_format,
                "dateFormat": date_format,
                "includeLinks": include_links,
                "includeSids": include_sids,
                "includeBetLimits": include_bet_limits,
                "includeRotationNumbers": include_rotation_numbers,
            },
            base_url=base_url,
            timeout=timeout,
            output=output,
            envelope=envelope,
        )

    _run(action)


@app.command("event-odds")
def event_odds(
    sport: SportArgument,
    event_id: EventIdArgument,
    markets: Annotated[
        list[str] | None,
        typer.Option("--market", "-m", help=f"Market key filter. {ListHelp}"),
    ] = None,
    regions: Annotated[
        list[str] | None,
        typer.Option("--region", "-r", help=f"Region filter. {ListHelp}"),
    ] = None,
    bookmakers: Annotated[
        list[str] | None,
        typer.Option("--bookmaker", "-b", help=f"Bookmaker filter. {ListHelp}"),
    ] = None,
    odds_format: Annotated[
        str | None,
        typer.Option("--odds-format", help="Odds format: american or decimal."),
    ] = None,
    date_format: Annotated[
        str | None,
        typer.Option("--date-format", help="Timestamp format: iso or unix."),
    ] = None,
    include_links: Annotated[
        bool | None,
        typer.Option("--include-links/--no-include-links", help="Include book links."),
    ] = None,
    include_sids: Annotated[
        bool | None,
        typer.Option("--include-sids/--no-include-sids", help="Include sportsbook IDs."),
    ] = None,
    include_bet_limits: Annotated[
        bool | None,
        typer.Option(
            "--include-bet-limits/--no-include-bet-limits",
            help="Include bet limits when supported.",
        ),
    ] = None,
    include_multipliers: Annotated[
        bool | None,
        typer.Option(
            "--include-multipliers/--no-include-multipliers",
            help="Include DFS multipliers when available.",
        ),
    ] = None,
    include_rotation_numbers: Annotated[
        bool | None,
        typer.Option(
            "--include-rotation-numbers/--no-include-rotation-numbers",
            help="Include home and away rotation numbers when available.",
        ),
    ] = None,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """Fetch odds for one event, including props and alternate markets."""

    def action() -> None:
        _validate_event_id(event_id)
        _dispatch(
            command_name="event-odds",
            path=f"{sport}/events/{event_id}/odds",
            params={
                "markets": _split_csv_values(markets),
                "regions": _split_csv_values(regions),
                "bookmakers": _split_csv_values(bookmakers),
                "oddsFormat": odds_format,
                "dateFormat": date_format,
                "includeLinks": include_links,
                "includeSids": include_sids,
                "includeBetLimits": include_bet_limits,
                "includeMultipliers": include_multipliers,
                "includeRotationNumbers": include_rotation_numbers,
            },
            base_url=base_url,
            timeout=timeout,
            output=output,
            envelope=envelope,
        )

    _run(action)


@app.command("event-markets")
def event_markets(
    sport: SportArgument,
    event_id: EventIdArgument,
    regions: Annotated[
        list[str] | None,
        typer.Option("--region", "-r", help=f"Region filter. {ListHelp}"),
    ] = None,
    bookmakers: Annotated[
        list[str] | None,
        typer.Option("--bookmaker", "-b", help=f"Bookmaker filter. {ListHelp}"),
    ] = None,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """List currently available markets for one event."""

    def action() -> None:
        _validate_event_id(event_id)
        _dispatch(
            command_name="event-markets",
            path=f"{sport}/events/{event_id}/markets",
            params={
                "regions": _split_csv_values(regions),
                "bookmakers": _split_csv_values(bookmakers),
            },
            base_url=base_url,
            timeout=timeout,
            output=output,
            envelope=envelope,
        )

    _run(action)


@app.command("participants")
def participants(
    sport: SportArgument,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """List participants for a sport when the service exposes them."""

    _dispatch(
        command_name="participants",
        path=f"{sport}/participants",
        params={},
        base_url=base_url,
        timeout=timeout,
        output=output,
        envelope=envelope,
    )


@app.command("scores")
def scores(
    sport: SportArgument,
    days_from: Annotated[
        int | None,
        typer.Option("--days-from", min=1, max=3, help="Days back for scores."),
    ] = None,
    date_format: Annotated[
        str | None,
        typer.Option("--date-format", help="Timestamp format: iso or unix."),
    ] = None,
    event_ids: Annotated[
        list[str] | None,
        typer.Option("--event-id", help=f"Event ID filter. {ListHelp}"),
    ] = None,
    date: Annotated[
        str | None,
        typer.Option("--date", help="Optional point-in-time date parameter."),
    ] = None,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """Fetch live or recent scores."""

    _dispatch(
        command_name="scores",
        path=f"{sport}/scores",
        params={
            "daysFrom": days_from,
            "dateFormat": date_format,
            "eventIds": _split_csv_values(event_ids),
            "date": date,
        },
        base_url=base_url,
        timeout=timeout,
        output=output,
        envelope=envelope,
    )


@app.command("historical-events")
def historical_events(
    sport: SportArgument,
    date: Annotated[str, typer.Option("--date", help="Snapshot timestamp in ISO 8601.")],
    date_format: Annotated[
        str | None,
        typer.Option("--date-format", help="Timestamp format: iso or unix."),
    ] = None,
    event_ids: Annotated[
        list[str] | None,
        typer.Option("--event-id", help=f"Event ID filter. {ListHelp}"),
    ] = None,
    commence_time_from: Annotated[
        str | None,
        typer.Option("--commence-time-from", help="ISO 8601 lower bound."),
    ] = None,
    commence_time_to: Annotated[
        str | None,
        typer.Option("--commence-time-to", help="ISO 8601 upper bound."),
    ] = None,
    include_rotation_numbers: Annotated[
        bool | None,
        typer.Option(
            "--include-rotation-numbers/--no-include-rotation-numbers",
            help="Include home and away rotation numbers when available.",
        ),
    ] = None,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """Fetch historical event metadata at a snapshot timestamp."""

    _dispatch(
        command_name="historical-events",
        path=f"historical/{sport}/events",
        params={
            "date": date,
            "dateFormat": date_format,
            "eventIds": _split_csv_values(event_ids),
            "commenceTimeFrom": commence_time_from,
            "commenceTimeTo": commence_time_to,
            "includeRotationNumbers": include_rotation_numbers,
        },
        base_url=base_url,
        timeout=timeout,
        output=output,
        envelope=envelope,
    )


@app.command("historical-odds")
def historical_odds(
    sport: SportArgument,
    date: Annotated[str, typer.Option("--date", help="Snapshot timestamp in ISO 8601.")],
    regions: Annotated[
        list[str] | None,
        typer.Option("--region", "-r", help=f"At least one region is required. {ListHelp}"),
    ] = None,
    markets: Annotated[
        list[str] | None,
        typer.Option("--market", "-m", help=f"Market key filter. {ListHelp}"),
    ] = None,
    odds_format: Annotated[
        str | None,
        typer.Option("--odds-format", help="Odds format: american or decimal."),
    ] = None,
    date_format: Annotated[
        str | None,
        typer.Option("--date-format", help="Timestamp format: iso or unix."),
    ] = None,
    include_rotation_numbers: Annotated[
        bool | None,
        typer.Option(
            "--include-rotation-numbers/--no-include-rotation-numbers",
            help="Include home and away rotation numbers when available.",
        ),
    ] = None,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """Fetch historical featured odds."""

    def action() -> None:
        resolved_regions = _split_csv_values(regions)
        if not resolved_regions:
            raise UsageError("historical-odds requires at least one --region value.")

        _dispatch(
            command_name="historical-odds",
            path=f"historical/{sport}/odds",
            params={
                "date": date,
                "regions": resolved_regions,
                "markets": _split_csv_values(markets),
                "oddsFormat": odds_format,
                "dateFormat": date_format,
                "includeRotationNumbers": include_rotation_numbers,
            },
            base_url=base_url,
            timeout=timeout,
            output=output,
            envelope=envelope,
        )

    _run(action)


@app.command("historical-event-odds")
def historical_event_odds(
    sport: SportArgument,
    event_id: EventIdArgument,
    date: Annotated[str, typer.Option("--date", help="Snapshot timestamp in ISO 8601.")],
    regions: Annotated[
        list[str] | None,
        typer.Option("--region", "-r", help=f"At least one region is required. {ListHelp}"),
    ] = None,
    markets: Annotated[
        list[str] | None,
        typer.Option("--market", "-m", help=f"Market key filter. {ListHelp}"),
    ] = None,
    odds_format: Annotated[
        str | None,
        typer.Option("--odds-format", help="Odds format: american or decimal."),
    ] = None,
    date_format: Annotated[
        str | None,
        typer.Option("--date-format", help="Timestamp format: iso or unix."),
    ] = None,
    include_multipliers: Annotated[
        bool | None,
        typer.Option(
            "--include-multipliers/--no-include-multipliers",
            help="Include DFS multipliers when available.",
        ),
    ] = None,
    include_rotation_numbers: Annotated[
        bool | None,
        typer.Option(
            "--include-rotation-numbers/--no-include-rotation-numbers",
            help="Include home and away rotation numbers when available.",
        ),
    ] = None,
    base_url: BaseUrlOption = None,
    timeout: TimeoutOption = 30.0,
    output: OutputOption = "json",
    envelope: EnvelopeOption = False,
) -> None:
    """Fetch historical odds for one event."""

    def action() -> None:
        _validate_event_id(event_id)
        resolved_regions = _split_csv_values(regions)
        if not resolved_regions:
            raise UsageError(
                "historical-event-odds requires at least one --region value."
            )

        _dispatch(
            command_name="historical-event-odds",
            path=f"historical/{sport}/events/{event_id}/odds",
            params={
                "date": date,
                "regions": resolved_regions,
                "markets": _split_csv_values(markets),
                "oddsFormat": odds_format,
                "dateFormat": date_format,
                "includeMultipliers": include_multipliers,
                "includeRotationNumbers": include_rotation_numbers,
            },
            base_url=base_url,
            timeout=timeout,
            output=output,
            envelope=envelope,
        )

    _run(action)


def _dispatch(
    *,
    command_name: str,
    path: str,
    params: dict[str, Any],
    base_url: str | None,
    timeout: float,
    output: str,
    envelope: bool,
) -> None:
    try:
        runtime = build_runtime(
            base_url=base_url,
            timeout=timeout,
            output=output,
            envelope=envelope,
        )
        client = OddsApiClient(base_url=runtime.base_url, timeout=runtime.timeout)
        result = client.get(path, params=params)
        emit_result(
            result=result,
            output=runtime.output,
            envelope=runtime.envelope,
            command_name=command_name,
        )
    except OddsCliError as exc:
        typer.secho(exc.message, err=True, fg=typer.colors.RED)
        raise typer.Exit(code=exc.exit_code) from exc


def _run(action: Any) -> None:
    try:
        action()
    except OddsCliError as exc:
        typer.secho(exc.message, err=True, fg=typer.colors.RED)
        raise typer.Exit(code=exc.exit_code) from exc


def _split_csv_values(values: Sequence[str] | None) -> list[str] | None:
    if not values:
        return None

    tokens: list[str] = []
    for value in values:
        for token in value.split(","):
            cleaned = token.strip()
            if cleaned:
                tokens.append(cleaned)
    return tokens or None


def _validate_event_id(event_id: str) -> None:
    if len(event_id) != 32:
        raise UsageError("Event IDs must be 32 characters long.")


def main() -> None:
    load_dotenv()
    app()
