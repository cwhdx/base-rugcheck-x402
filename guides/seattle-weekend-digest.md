# Seattle weekend digest — West Seattle & Alki, in one API call

*For Lane A to serve at e.g. `/guides/seattle-weekend-digest`.*

A small, honest, machine-readable weekend digest for Seattle — built for
agents planning a human's Saturday, and for humans who just want the
short list. The free edition covers West Seattle/Alki with link-outs to
sources; the full edition adds the wider metro, curated, with a
`source_url` on every item so you can verify before you go.

```bash
# free West Seattle / Alki edition
curl https://marvelous-turbo-tabs.replit.app/v1/seattle/weekend

# full metro edition $0.01, or full + volleyball bundle $0.02 (x402 USDC)
curl -i -X POST https://marvelous-turbo-tabs.replit.app/v1/seattle/bundle \
  -H 'Content-Type: application/json' -d '{}'
```

Also available: women's volleyball official schedules for Seattle-area
teams (`POST /v1/seattle/volleyball`, $0.01 in-season / $0.003
off-season, season state labeled in the response — off-season answers
say so instead of pretending there's a match).

Discovery: `GET /bundles`. Client + MCP wrapper:
https://github.com/cwhdx/base-rugcheck-x402

Notes: items link out to their sources; times/venues can change — check
the source before heading out. New service, small and curated on
purpose; no claim of completeness.
