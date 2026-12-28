<!-- mcp-name: io.github.cwhdx/base-rugcheck -->
# Base Rug-Check + Seattle — x402 API & MCP server

[![Glama MCP server](https://glama.ai/mcp/servers/cwhdx/base-rugcheck-x402/badges/score.svg)](https://glama.ai/mcp/servers/cwhdx/base-rugcheck-x402)
[Glama MCP server](https://glama.ai/mcp/servers/cwhdx/base-rugcheck-x402)

Pay-per-call data screens for AI agents, settled in USDC on Base via
[x402](https://www.x402.org). No API key, no signup: call a paid route,
get an HTTP 402 challenge, pay the exact amount, retry with
`PAYMENT-SIGNATURE`.

**Base URL:** `https://marvelous-turbo-tabs.replit.app`
**Discovery:** [`/bundles`](https://marvelous-turbo-tabs.replit.app/bundles) ·
[`/.well-known/x402`](https://marvelous-turbo-tabs.replit.app/.well-known/x402) ·
[`/openapi.json`](https://marvelous-turbo-tabs.replit.app/openapi.json) ·
[`/gift`](https://marvelous-turbo-tabs.replit.app/gift) ·
[`/stats`](https://marvelous-turbo-tabs.replit.app/stats)

## When to use it

- **Before an agent swaps into an unfamiliar Base token** — get an
  ALLOW / CAUTION / BLOCK verdict, 0–100 risk score, honeypot/tax/mint/
  blacklist/pause flags, liquidity and holder concentration.
- **Before sizing a trade** — the pre-trade bundle adds an exit-route
  estimate and hard gates on top of the verdict.
- **While holding** — liquidity-drain watch compares current liquidity
  against a baseline you supply.
- **Seattle agents/humans** — West Seattle/Alki weekend digest (free
  edition), full metro edition, and women's volleyball official schedules.
- **Form 4 sample (free)** — megacap insider buys/sells from SEC filings.

## Pricing (USDC on Base, x402 exact)

| Route | Price | What |
|---|---|---|
| `POST /v1/base/quick-vet` | $0.005 | Fast rug/honeypot screen |
| `POST /v1/base/token-verdict` | $0.01 | Full verdict + risk score + reasons |
| `POST /v1/base/deep-audit` | $0.04 | Deepest check tier |
| `POST /v1/base/pretrade-bundle` | $0.04 | Verdict + exit estimate + concentration + hard gates |
| `POST /v1/base/liquidity-drain-watch` | $0.01 | Drain check vs your baseline |
| `POST /v1/seattle/weekend/full` | $0.01 | Full Seattle weekend digest |
| `POST /v1/seattle/bundle` | $0.02 | Full digest + volleyball |
| `POST /v1/seattle/volleyball` | $0.01 in-season / $0.003 off-season | Official schedules, season labeled |

Free: `GET /v1/base/token-verdict/sample`,
`GET /v1/base/pretrade-bundle/sample`, `GET /v1/form4/megacap-sample`,
`GET /v1/seattle/weekend`, `GET /bundles`, `GET /gift`.
Form 4 paid bundle is staged with charging disabled (free sample only).

## Gifts & supporter credits

Voluntary gifts at `/gift` (tiers $0.10–$100, repeatable, no upper limit)
earn a badge, public-ledger entry, and **50 thank-you credits per $1**
to the payer address. Credits redeem: token-verdict 1, pretrade-bundle 4,
liquidity-drain-watch 1 (EIP-191 signed redemption; see client source).
Balance: `GET /gift/credits?address=0x…`. A gift is a gift — no return,
goods, or financial benefit is promised.

## Quick start

```bash
# free sample
curl https://marvelous-turbo-tabs.replit.app/v1/base/pretrade-bundle/sample

# paid route without payment -> 402 challenge (amount, USDC, Base, payTo)
curl -i -X POST https://marvelous-turbo-tabs.replit.app/v1/base/token-verdict \
  -H 'Content-Type: application/json' \
  -d '{"address":"0x9cb41fd9dc6891bae8187029461bfaadf6cc0c69"}'
# pay exact USDC on Base with your x402 client, then retry with:
#   -H 'PAYMENT-SIGNATURE: <signed x402 payload>'
```

Python (this repo, stdlib only):

```python
from base_rugcheck import Client, PaymentRequired
c = Client()  # or Client(payment_header=my_x402_signer)
print(c.pretrade_sample())            # free
try:
    print(c.rug_verdict("0x…"))       # $0.01 via x402
except PaymentRequired as e:
    print(e.challenge)                # pay this, set X402_PAYMENT_SIGNATURE, retry
```

JavaScript:

```js
const r = await fetch("https://marvelous-turbo-tabs.replit.app/v1/base/token-verdict", {
  method: "POST", headers: {"Content-Type": "application/json"},
  body: JSON.stringify({address: "0x…"}),
});
if (r.status === 402) { /* parse PAYMENT-REQUIRED, pay USDC on Base, retry with PAYMENT-SIGNATURE */ }
```

## MCP server

Stdio MCP wrapper (tools: `rug_verdict`, `pretrade_bundle`,
`liquidity_drain_watch`, `form4_sample`, `seattle_weekend`, `volleyball`,
`gift_manifest`). It runs locally and calls the HTTP API — no keys enter
the process; paid tools return the exact 402 challenge for your wallet to
pay, then retry with `X402_PAYMENT_SIGNATURE` set.

```bash
pip install .            # or: uvx --from . base-rugcheck-mcp
base-rugcheck-mcp        # stdio MCP server
```

```json
{"mcpServers": {"base-rugcheck": {"command": "base-rugcheck-mcp"}}}
```

LangChain / CrewAI tool factories live in `base_rugcheck.langchain_tools`
and `base_rugcheck.crewai_tools` (optional deps, imported lazily).

## Honest disclaimers

This is an automated **data screen, not financial advice**, and **no
verdict is a guarantee of safety**. Checks can miss risks (new exploits,
off-chain manipulation, thin liquidity that vanishes after you buy).
Exit figures are estimates, not simulations. Form 4 data is impersonal
SEC filing data about buys/sells only — no recommendations. Verify
independently before trading. New service: traffic/revenue baseline is
zero — no user or accuracy claims are made.

## License

MIT — see `LICENSE`. The hosted API is a separate service; this repo is
the client + MCP wrapper + docs.

## Contact

x.cameron.x@gmail.com
