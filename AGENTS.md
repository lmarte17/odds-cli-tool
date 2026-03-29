# AGENTS.md

This CLI is intended to be safe and predictable for both humans and LLM agents.

When running from this repository, prefer:

```bash
PYTHONPATH=src uv run python -m odds_cli ...
```

## Core Rules

- Default output is JSON. Keep it unless a human explicitly asks for tables.
- Use `--envelope` when request URL or quota headers matter.
- Multi-value filters accept repeated flags and comma-separated values.
- The CLI accepts either `http://host` or `http://host/api` in `ODDS_API_BASE_URL`.
- Do not invent event ids. Discover them with `events`.
- Do not invent posted markets. Discover them with `event-markets`.
- Use `event-odds` for props, alternate lines, and event-specific detail.
- Use `featured-odds` for featured markets across multiple events.
- Historical odds commands require `--date` and at least one `--region`.
- `--bookmaker` and `--region` may be combined; the service follows upstream precedence.

## Command Chooser

- Reachability check: `odds health`
- Sport discovery: `odds sports`
- Event discovery: `odds events <sport>`
- Participant discovery: `odds participants <sport>`
- Market discovery for one event: `odds event-markets <sport> <event-id>`
- Featured odds across events: `odds featured-odds <sport>`
- Props or one-event odds: `odds event-odds <sport> <event-id>`
- Live or recent results: `odds scores <sport>`
- Historical event metadata: `odds historical-events <sport> --date ...`
- Historical featured odds: `odds historical-odds <sport> --date ... --region ...`
- Historical one-event odds: `odds historical-event-odds <sport> <event-id> --date ... --region ...`

## Recommended Agent Workflow

1. Run `odds health`.
2. Run `odds sports` or `odds sports --all` if sport discovery is needed.
3. Run `odds events <sport>` to get valid event ids.
4. If you need props or non-featured markets, run `odds event-markets <sport> <event-id>`.
5. Use `odds featured-odds` for featured market snapshots.
6. Use `odds event-odds` for props, alternates, and one-event detail.
7. Add `--envelope` for quota-aware workflows or audit trails.

## Good Defaults

- Prefer `--date-format iso`.
- Prefer `--odds-format decimal` for cross-book comparisons unless the user explicitly wants American odds.
- Use `--include-rotation-numbers` when correlating lines to market screens or tickets.
- Use `--include-multipliers` when asking for DFS-style multiplier data on event odds.

## Copy-Paste Examples

```bash
export ODDS_API_BASE_URL="https://web-production-2dfa.up.railway.app/"

PYTHONPATH=src uv run python -m odds_cli health
PYTHONPATH=src uv run python -m odds_cli sports --all
PYTHONPATH=src uv run python -m odds_cli events basketball_nba --include-rotation-numbers
PYTHONPATH=src uv run python -m odds_cli participants basketball_nba
PYTHONPATH=src uv run python -m odds_cli event-markets basketball_nba 6ddf73112fefbe7dcb275c09ebdae6a6 --region us
PYTHONPATH=src uv run python -m odds_cli featured-odds basketball_nba --market h2h --region us --odds-format decimal --date-format iso --envelope
PYTHONPATH=src uv run python -m odds_cli event-odds basketball_nba 6ddf73112fefbe7dcb275c09ebdae6a6 --market player_points --region us --include-multipliers --include-rotation-numbers
PYTHONPATH=src uv run python -m odds_cli scores basketball_nba --days-from 1
PYTHONPATH=src uv run python -m odds_cli historical-events basketball_nba --date 2025-11-01T18:00:00Z
```

## Failure Handling

- If the CLI returns `HTTP 4xx`, treat it as a request problem or access limitation.
- If the CLI returns `HTTP 5xx` or `HTTP 502`, treat it as an upstream or deployment problem first.
- If a historical call fails, verify the exact `--date`, the required `--region`, and whether the deployment has historical access upstream.
