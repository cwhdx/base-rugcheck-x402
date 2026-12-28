# Rug-check a Base token before you buy — a 1-cent pre-trade screen for agents

*For Lane A to serve at e.g. `/guides/rug-check-before-buying-on-base`.
Honest framing throughout; no user/accuracy claims (baseline traffic is 0).*

Most Base token losses aren't bad market calls — they're structural:
honeypots you can't sell, mint functions that dilute you, blacklist/pause
switches, punitive sell taxes, one wallet holding most of the supply, or
liquidity so thin your exit moves the price to zero. An automated screen
can't catch everything, but it can catch the structural stuff in seconds,
before the swap, for less than a cent.

## What the screen checks

- Honeypot / sellability flags, buy & sell taxes
- Mint, blacklist, pause and other owner-control flags
- Liquidity depth and liquidity/market-cap ratio
- Holder concentration (largest non-contract holder share)
- A single ALLOW / CAUTION / BLOCK verdict with a 0–100 risk score and
  plain-language reasons

The pre-trade bundle adds an exit-route estimate for your planned trade
size plus hard gates (unknown holder labels fail closed).

## Try it free, then pay per call

```bash
# free sample response shape
curl https://marvelous-turbo-tabs.replit.app/v1/base/pretrade-bundle/sample

# paid verdict: first call returns HTTP 402 with the exact USDC amount
curl -i -X POST https://marvelous-turbo-tabs.replit.app/v1/base/token-verdict \
  -H 'Content-Type: application/json' \
  -d '{"address":"0x…token contract…"}'
```

Prices (USDC on Base via x402, no API key): quick-vet $0.005,
token-verdict $0.01, deep-audit / pretrade-bundle $0.04,
liquidity-drain-watch $0.01. Pay the 402 challenge with any x402 client
and retry with `PAYMENT-SIGNATURE`. MCP tool, Python client and
LangChain/CrewAI wrappers: https://github.com/cwhdx/base-rugcheck-x402

## How to read a verdict

- **BLOCK** — a hard structural flag fired. Don't swap; if you already
  hold it, check whether you can still sell.
- **CAUTION** — read the reasons (e.g. concentrated holders, thin
  liquidity). Size down or skip; re-check before adding.
- **ALLOW** — no structural flags found *by this screen*. That is not a
  safety guarantee and not a recommendation to buy.

## Limits, plainly

This is a data screen, not financial advice. Automated checks can miss
risks: novel exploits, off-chain manipulation, liquidity pulled after
your check, social-engineering around the token. Exit figures are
estimates, not simulations. Verify independently before trading, and
never risk money you can't afford to lose.
