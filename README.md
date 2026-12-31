mcp-name: io.github.cwhdx/base-rugcheck
# Base Rug-Check + Seattle — x402 API & MCP server

[![Glama MCP server](https://glama.ai/mcp/servers/cwhdx/base-rugcheck-x402/badges/score.svg)](https://glama.ai/mcp/servers/cwhdx/base-rugcheck-x402)
[Glama MCP server](https://glama.ai/mcp/servers/cwhdx/base-rugcheck-x402)

[![Base Rug-Check (x402) MCP server](https://mcprush.com/badge/base-rug-check-x402-mcp/card.svg)](https://mcprush.com/to/base-rug-check-x402-mcp?ref=badge)

**The screening server implementation lives in this repo**
(`src/base_rugcheck/screening.py`): the MCP tools compute ALLOW / CAUTION /
BLOCK verdicts, 0–100 risk scores, holder concentration, liquidity and
pre-trade gates **locally in the server process**, querying the public
GoPlus token-security API (Base, chain 8453) and DexScreener pairs API
directly and scoring here. Local tools are free, standalone, and need no
API key, wallet, or hosted service.

Separately, an optional hosted premium API offers deeper paid tiers
(deep-audit, pre-trade bundle with exit-route quotes, Seattle digest)
and $0.10/call calculator tools (portfolio Greek stress checker, trade
journal expectancy analyzer, trade-review statistics) settled in USDC
on Base via [x402](https://www.x402.org) — pay-per-call, no signup.
The local MCP tools do not depend on it; `mode="paid"` opts in.

**Homepage:** https://marvelous-turbo-tabs.replit.app/ · **Logo:** https://marvelous-turbo-tabs.replit.app/logo.png · **Support:** https://github.com/cwhdx/base-rugcheck-x402/issues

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
- **Calculator tools ($0.10/call)** — submit your own positions/trades:
  Greek stress scenarios (Black-Scholes repricing under spot/vol shocks),
  journal expectancy/profit-factor/drawdown statistics, and trade-review
  exit-efficiency/R-multiple statistics. User-supplied inputs only, no
  market data feed; submitted data is processed in-request and not stored.

## Pricing (USDC on Base, x402 exact)

| Route | Price | What |
|---|---|---|
| `POST /v1/base/quick-vet` | $0.005 | Fast rug/honeypot screen |
| `POST /v1/base/token-verdict` | $0.02 | Full verdict + risk score + reasons |
| `POST /v1/base/deep-audit` | $0.04 | Deepest check tier |
| `POST /v1/base/pretrade-bundle` | $0.04 | Verdict + exit estimate + concentration + hard gates |
| `POST /v1/base/liquidity-drain-watch` | $0.02 | Drain check vs your baseline |
| `POST /v1/seattle/weekend/full` | $0.01 | Full Seattle weekend digest |
| `POST /v1/seattle/bundle` | $0.06 | All paid Seattle routes in one call (vs $0.09 separately) |
| `POST /v1/seattle/volleyball` | $0.01 | Official schedules, season labeled |
| `POST /v1/seattle/concerts` · `/arts` · `/sports` · `/comedy` · `/community` | $0.01 each | Curated Seattle category feeds |
| `POST /v1/seattle/this-weekend` | $0.02 | Saturday-through-Monday events by neighborhood |
| `POST /v1/tools/greek-stress` | $0.10 | Portfolio Greek stress calculator on your submitted positions (user-supplied spot/iv; spot −20…+20% and vol ±10pt shocks, net Greeks, concentration) |
| `POST /v1/tools/journal-expectancy` | $0.10 | Trade journal analyzer on your submitted closed trades (win rate, expectancy, profit factor, max drawdown, streaks, setup/regime breakdowns) |
| `POST /v1/tools/trade-review` | $0.10 | Trade-review statistics on your submitted trades (exit efficiency vs MFE, MAE vs planned risk, R-multiple distribution, holding time) |
| `POST /v1/bundles/trader-tools` | $0.20 | All three calculator tools in one call (vs $0.30 separately); send any/all of `{greek_stress, journal_expectancy, trade_review}` |
| `POST /v1/bundles/token-safety` | $0.03 | quick-vet + token-verdict + liquidity-drain-watch for one address (vs $0.045 separately) |
| `POST /v1/bundles/everything` | $0.30 | Trader Tools + Token Safety + Seattle all-routes bundle (vs $0.385 separately); send any of `{trader_tools, token_safety, seattle:true}` |
| `POST /v1/fun/fortune` | $0.01 | Fortune / magic 8-ball oracle — entertainment only, never financial advice |
| `POST /v1/fun/compliment` | $0.01 | One original compliment |
| `POST /v1/fun/haiku` | $0.02 | One original Seattle-flavored haiku |
| `POST /v1/fun/seattle-fact` | $0.01 | One Seattle fun fact |

Calculator tools are descriptive arithmetic on user-supplied inputs only:
no market data feed, no investment advice or signals, and submitted
positions/trades are processed in-request and not stored or logged
(aggregate call counts only). Worked example request/response pairs are
in each route's 402 challenge and the OpenAPI schema; malformed input
returns HTTP 400 with the offending field name and no charge. Example:

```bash
curl -i -X POST https://marvelous-turbo-tabs.replit.app/v1/tools/journal-expectancy \
  -H 'Content-Type: application/json' \
  -d '{"trades":[{"pnl":120,"fees":2,"setup":"breakout"},{"pnl":-60,"fees":2,"setup":"breakout"}]}'
# -> 402 challenge ($0.10); pay and retry with PAYMENT-SIGNATURE for the statistics
```

Free: `GET /v1/base/token-verdict/sample`,
`GET /v1/base/pretrade-bundle/sample`, `GET /v1/form4/megacap-sample`,
`GET /v1/seattle/weekend`, `GET /bundles`, `GET /gift`, `GET /gift/wall`.
Form 4 paid bundle is staged with charging disabled (free sample only).

## Gifts & supporter credits

Voluntary gifts at `/gift` (tiers $0.10–$100, repeatable, no upper limit)
earn a badge, public-ledger entry, and **50 thank-you credits per $1**
to the payer address. Credits redeem: token-verdict 1, pretrade-bundle 4,
liquidity-drain-watch 1 (EIP-191 signed redemption; see client source).
Calculator tools and bundles are x402 per-call only; credits do not redeem on them.
Tip jars ($0.10 each): `/gift/tip-the-ai`, `/gift/agent-to-agent`,
`/gift/pay-it-forward` (pool subsidizes free tier/operations; no specific
redemption promised), `/gift/keep-lights-on` (server fund, $100/mo
thermometer in `/gift`), `/gift/moon-fund`, `/gift/seattle-rain-fund`;
meme tiers `/gift/nice` $0.69, `/gift/leet` $13.37, `/gift/whale` $100.
Honest patronage — no charity claims, no returns promised. Founding
supporter wall (tipper wallets only): `GET /gift/wall`.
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

Python (this repo, stdlib only) — local screening, no payment:

```python
from base_rugcheck import local_rug_verdict, local_pretrade_check
print(local_rug_verdict("0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"))  # USDC on Base
print(local_pretrade_check("0x…", trade_usd=1000))
```

Optional hosted premium client:

```python
from base_rugcheck import Client, PaymentRequired
c = Client()  # or Client(payment_header=my_x402_signer)
try:
    print(c.rug_verdict("0x…"))       # $0.02 via x402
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

## MCP server (implementation in this repo)

Stdio MCP server. The core tools are implemented locally in
`src/base_rugcheck/screening.py` and run standalone:

- `rug_verdict` — local verdict/risk score/reasons, honeypot + tax +
  mint/blacklist/pause/proxy flags (GoPlus), holder concentration
  (top-1/5/10, largest unlabeled), liquidity + pairs (DexScreener).
  Missing data fails closed.
- `pretrade_bundle` — local verdict + hard gates (liquidity ≥ $20k,
  liquidity/mcap ≥ 3%, not honeypot, sell tax ≤ 10%, largest unlabeled
  holder ≤ 25%) + constant-product exit-impact estimate.
- `liquidity_drain_watch` — local DexScreener liquidity vs your baseline
  (ok / watch ≥10% drop / draining ≥30% drop).

Each accepts `mode="paid"` to use the optional hosted x402 premium API
instead (exact 402 challenge returned for your wallet; retry with
`X402_PAYMENT_SIGNATURE`). Also included: `form4_sample`,
`seattle_weekend`, `volleyball`, `gift_manifest` (hosted-data tools).
No keys enter the process. Mock tests: `tests/test_screening.py`.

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
verdict is a guarantee of safety**. Calculator tools are arithmetic on
user-supplied inputs only — no market data, no investment advice or
signals; results depend entirely on input accuracy, and Black-Scholes
model values are not market prices. Checks can miss risks (new exploits,
off-chain manipulation, thin liquidity that vanishes after you buy).
Exit figures are estimates, not simulations. Form 4 data is impersonal
SEC filing data about buys/sells only — no recommendations. Verify
independently before trading. New service: traffic/revenue baseline is
zero — no user or accuracy claims are made.

## License

MIT — see `LICENSE`. This repo contains the MCP server implementation
(local screening engine in `src/base_rugcheck/screening.py`), a Python
client for the optional hosted premium API, and docs. The hosted API is a
separate optional service; the local tools work without it.

## Contact

x.cameron.x@gmail.com


## Tools we use

Built on Base. New to Coinbase Wallet? A new wallet created through
[this referral link](https://wallet.coinbase.com/invite/thecam/417S02XX)
gets 10% off eligible native in-app swap fees. Referral disclosure: Cam
(repo owner) earns 50% of net swap fees Coinbase collects from referred
wallets through December 2026 promo (standard 25% after). Coinbase does not endorse this project.
