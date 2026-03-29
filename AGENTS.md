# AGENTS.md

This CLI is intended to be safe and predictable for both humans and LLM agents.

## Operating Rules

- Default output is JSON. Keep it unless a human explicitly wants tables.
- `--envelope` adds request and quota metadata around the API body.
- Multi-value filters accept repeated flags and comma-separated values.
- `--bookmaker` can be combined with `--region`; the service follows vendor precedence and prioritizes bookmaker-specific requests.
- For live props or alternate markets, use `event-odds`, not `featured-odds`.
- Use `event-markets` to discover which markets are currently posted for an event before calling `event-odds`.
- Historical odds commands require `--date` and at least one `--region`.
- The CLI accepts either `http://host` or `http://host/api` in `ODDS_API_BASE_URL`.

## Recommended Agent Workflow

1. Call `odds health` before a larger sequence.
2. Discover sports with `odds sports`.
3. Discover event IDs with `odds events <sport>`.
4. Use `odds event-markets <sport> <event-id>` if you need market discovery.
5. Use `odds featured-odds` for featured markets.
6. Use `odds event-odds` for props, period markets, or alternates.
7. Add `--envelope` when quota tracking matters.

## Common Examples

```bash
odds health
odds sports
odds events baseball_mlb --commence-time-from 2026-03-28T00:00:00Z --commence-time-to 2026-03-28T23:59:59Z
odds event-markets basketball_nba da359da99aa27e97d38f2df709343998 --region us
odds featured-odds basketball_nba --market h2h,spreads --region us --envelope
odds event-odds basketball_nba da359da99aa27e97d38f2df709343998 --market player_points --region us --include-multipliers
odds historical-events basketball_nba --date 2025-11-01T18:00:00Z
```
