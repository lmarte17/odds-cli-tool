# odds-cli

Agent-friendly CLI for the Odds Service API.

This tool is designed for two modes of use:

- LLM agents that need predictable JSON, low ambiguity, and copy-paste command patterns.
- Humans who want quick terminal access to sports, events, odds, participants, scores, and historical snapshots.

## Why This CLI

- JSON is the default output, so agents can parse results directly.
- `--output table` gives humans a readable terminal view.
- `--envelope` wraps the API body with `status_code`, `request_url`, and quota headers.
- Multi-value filters accept either repeated flags or comma-separated values.
- The CLI accepts either a service root URL like `https://host` or an API URL like `https://host/api`.

## Install

### With uv

```bash
uv sync --extra dev
PYTHONPATH=src uv run python -m odds_cli --help
```

### With pip

```bash
python -m pip install .
odds --help
```

### From source without installing

```bash
PYTHONPATH=src .venv/bin/python -m odds_cli --help
```

For agents running directly inside this repository, the most reliable invocation is:

```bash
PYTHONPATH=src uv run python -m odds_cli --help
```

## Configure the API URL

Set the base URL once, then run commands without repeating it:

```bash
export ODDS_API_BASE_URL="https://web-production-2dfa.up.railway.app/"
```

The CLI normalizes both of these correctly:

- `https://web-production-2dfa.up.railway.app/`
- `https://web-production-2dfa.up.railway.app/api`

Optional environment variables:

- `ODDS_API_BASE_URL`: service root or `/api` URL
- `ODDS_CLI_TIMEOUT`: request timeout in seconds
- `ODDS_CLI_OUTPUT`: `json` or `table`

## Quick Start

These examples use the repo-local invocation that works without relying on a prebuilt console script:

```bash
PYTHONPATH=src uv run python -m odds_cli health
PYTHONPATH=src uv run python -m odds_cli sports --all
PYTHONPATH=src uv run python -m odds_cli events basketball_nba --include-rotation-numbers
PYTHONPATH=src uv run python -m odds_cli featured-odds basketball_nba --market h2h --region us --envelope
PYTHONPATH=src uv run python -m odds_cli scores basketball_nba --days-from 1
```

## Command Selection Guide

Use the command that matches the question you are answering:

| Need | Command |
| --- | --- |
| Confirm the service is reachable | `odds health` |
| List available sports | `odds sports` |
| List events for one sport | `odds events <sport>` |
| List participants for a sport | `odds participants <sport>` |
| Discover which markets exist for one event | `odds event-markets <sport> <event-id>` |
| Get featured odds across many events | `odds featured-odds <sport>` |
| Get odds for one event, including props and alternates | `odds event-odds <sport> <event-id>` |
| Get recent or live scores | `odds scores <sport>` |
| Get historical event metadata at a snapshot time | `odds historical-events <sport> --date ...` |
| Get historical featured odds at a snapshot time | `odds historical-odds <sport> --date ... --region ...` |
| Get historical odds for one event at a snapshot time | `odds historical-event-odds <sport> <event-id> --date ... --region ...` |

## Output Rules

Default output is JSON:

```bash
PYTHONPATH=src uv run python -m odds_cli sports
```

Human-readable table output:

```bash
PYTHONPATH=src uv run python -m odds_cli sports --output table
```

Envelope output for agents that need metadata:

```bash
PYTHONPATH=src uv run python -m odds_cli featured-odds basketball_nba --market h2h --region us --envelope
```

Envelope shape:

```json
{
  "ok": true,
  "status_code": 200,
  "request_url": "https://.../api/basketball_nba/odds?...",
  "quota": {
    "x-requests-last": "1",
    "x-requests-remaining": "490",
    "x-requests-used": "10"
  },
  "body": {
    "...": "service response"
  }
}
```

## Agent Usage Rules

If you are calling this CLI from an agent:

- Prefer JSON output. Only use `--output table` when a human explicitly wants a table.
- Do not guess event ids. Discover them with `odds events <sport>`.
- Do not guess posted props markets. Discover them with `odds event-markets <sport> <event-id>`.
- Use `event-odds` for props, alternate lines, and one-event market detail.
- Use `featured-odds` for featured markets across multiple events.
- Add `--envelope` when quota tracking, auditing, or request replay matters.
- Use exact ISO 8601 timestamps for `--date`, `--commence-time-from`, and `--commence-time-to`.
- For historical odds commands, include at least one `--region`.
- `--bookmaker` and `--region` may be combined; the underlying service follows vendor precedence.

## Recommended Workflows

### Live featured market workflow

```bash
PYTHONPATH=src uv run python -m odds_cli health
PYTHONPATH=src uv run python -m odds_cli sports
PYTHONPATH=src uv run python -m odds_cli featured-odds basketball_nba --market h2h --region us --envelope
```

### Live props workflow

```bash
PYTHONPATH=src uv run python -m odds_cli events basketball_nba --include-rotation-numbers
PYTHONPATH=src uv run python -m odds_cli event-markets basketball_nba <event-id> --region us
PYTHONPATH=src uv run python -m odds_cli event-odds basketball_nba <event-id> --market player_points --region us --include-multipliers --include-rotation-numbers
```

### Participant discovery workflow

```bash
PYTHONPATH=src uv run python -m odds_cli participants basketball_nba
```

### Historical workflow

```bash
PYTHONPATH=src uv run python -m odds_cli historical-events basketball_nba --date 2025-11-01T18:00:00Z
PYTHONPATH=src uv run python -m odds_cli historical-odds basketball_nba --date 2025-11-01T18:00:00Z --region us --market h2h
```

## Command Examples

List all sports, including inactive or out-of-season entries:

```bash
PYTHONPATH=src uv run python -m odds_cli sports --all
```

List NBA events with rotation numbers:

```bash
PYTHONPATH=src uv run python -m odds_cli events basketball_nba --include-rotation-numbers
```

Filter events by time window:

```bash
PYTHONPATH=src uv run python -m odds_cli events baseball_mlb \
  --commence-time-from 2026-03-29T00:00:00Z \
  --commence-time-to 2026-03-29T23:59:59Z
```

Get featured NBA moneylines from US books:

```bash
PYTHONPATH=src uv run python -m odds_cli featured-odds basketball_nba \
  --market h2h \
  --region us \
  --odds-format decimal \
  --date-format iso \
  --include-rotation-numbers
```

Discover available markets for a specific event:

```bash
PYTHONPATH=src uv run python -m odds_cli event-markets basketball_nba 6ddf73112fefbe7dcb275c09ebdae6a6 --region us
```

Get player props for one event:

```bash
PYTHONPATH=src uv run python -m odds_cli event-odds basketball_nba 6ddf73112fefbe7dcb275c09ebdae6a6 \
  --market player_points \
  --region us \
  --odds-format american \
  --date-format iso \
  --include-multipliers \
  --include-rotation-numbers
```

Get recent scores:

```bash
PYTHONPATH=src uv run python -m odds_cli scores basketball_nba --days-from 1
```

Get table output for humans:

```bash
PYTHONPATH=src uv run python -m odds_cli sports --output table
```

## Historical Data Notes

- Historical commands require an exact snapshot timestamp via `--date`.
- `historical-odds` and `historical-event-odds` require at least one `--region`.
- Historical access depends on the upstream Odds API plan and deployment behavior.
- On March 29, 2026, the live deployment handled normal read paths successfully, while a historical events request at `2025-11-01T18:00:00Z` returned `HTTP 502: Application failed to respond`.

## Development

Run tests:

```bash
uv run pytest
```

Run the CLI from source:

```bash
PYTHONPATH=src uv run python -m odds_cli health --base-url https://web-production-2dfa.up.railway.app/
```

## Related File

For short agent-operating guidance, see `AGENTS.md`.
