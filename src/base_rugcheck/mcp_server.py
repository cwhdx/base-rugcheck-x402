#!/usr/bin/env python3
"""Stdio MCP server with real local screening implementation.

The rug/pretrade/drain tools compute verdicts locally in this process
(screening.py: direct GoPlus + DexScreener public APIs, scored here) --
standalone, free, no API key. Optional premium mode="paid" calls the
hosted x402 API instead: on HTTP 402 the tool returns the exact challenge
(amount, USDC on Base eip155:8453, payTo) with instructions to pay and
retry with PAYMENT-SIGNATURE (env X402_PAYMENT_SIGNATURE) or redeem gift
credits (env X402_SUPPORTER_ADDRESS/X402_SUPPORTER_SIGNATURE). Keys never enter
this process. Data screen only; not financial advice, no safety guarantee.
"""
import json, sys
from .client import Client, PaymentRequired
from . import screening

PAY = (" Paid via x402: call once to get the HTTP 402 challenge, pay the exact "
       "USDC amount on Base (eip155:8453) with your wallet/x402 client, then retry "
       "with PAYMENT-SIGNATURE set (env X402_PAYMENT_SIGNATURE), or redeem supporter "
       "gift credits (50 credits per $1 gifted; env X402_SUPPORTER_ADDRESS + "
       "X402_SUPPORTER_SIGNATURE). Not financial advice; no safety guarantee.")
ADDR = {"type": "object", "properties": {"address": {"type": "string",
        "description": "Base token contract address, 0x + 40 hex"}}, "required": ["address"]}
TOOLS = [
 {"name": "rug_verdict", "description": "ALLOW/CAUTION/BLOCK rug/honeypot verdict + 0-100 risk score + holder concentration + liquidity for a Base token before swapping. Default mode=local: computed in this server from public GoPlus + DexScreener APIs, free, standalone. Optional mode=paid: hosted x402 premium tiers quick-vet $0.005, token-verdict $0.01, deep-audit $0.04." + PAY,
  "inputSchema": {"type": "object", "properties": {"address": ADDR["properties"]["address"],
    "mode": {"type": "string", "enum": ["local", "paid"], "default": "local"},
    "tier": {"type": "string", "enum": ["quick-vet", "token-verdict", "deep-audit"], "default": "token-verdict"}}, "required": ["address"]}},
 {"name": "pretrade_bundle", "description": "Pre-trade safety check: local verdict + hard gates (liquidity, liq/mcap, honeypot, sell tax, unlabeled holder) + exit-impact estimate, computed in this server, free. Optional mode=paid: hosted x402 bundle $0.04/call (4 gift credits) with exit-route quotes." + PAY,
  "inputSchema": {"type": "object", "properties": {"address": ADDR["properties"]["address"],
    "mode": {"type": "string", "enum": ["local", "paid"], "default": "local"},
    "trade_usd": {"type": "number", "description": "Planned trade size USD (optional)"}}, "required": ["address"]}},
 {"name": "liquidity_drain_watch", "description": "Stateless liquidity-drain check vs a baseline you supply, computed locally from DexScreener, free. Optional mode=paid: hosted x402 $0.01/call (1 gift credit)." + PAY,
  "inputSchema": {"type": "object", "properties": {"address": ADDR["properties"]["address"],
    "mode": {"type": "string", "enum": ["local", "paid"], "default": "local"},
    "baseline_liquidity_usd": {"type": "number"}}, "required": ["address"]}},
 {"name": "form4_sample", "description": "FREE sample: megacap SEC Form 4 insider buys/sells (NVDA/AAPL/GOOGL/MSFT/AMZN), SEC-linked, impersonal data, no recommendations. Paid bundle staged, charging disabled.",
  "inputSchema": {"type": "object", "properties": {}}},
 {"name": "seattle_weekend", "description": "Seattle/West Seattle weekend digest. Free edition GET /v1/seattle/weekend; full metro edition $0.01, bundle with volleyball $0.02." + PAY,
  "inputSchema": {"type": "object", "properties": {"edition": {"type": "string", "enum": ["free", "full", "bundle"], "default": "free"}}}},
 {"name": "volleyball", "description": "Women's volleyball official schedules (Seattle-area teams). $0.01 in-season, $0.003 off-season (season labeled in response)." + PAY,
  "inputSchema": {"type": "object", "properties": {}}},
 {"name": "gift_manifest", "description": "FREE: gift/patronage manifest — tiers $0.10-$100 via x402, badges, public ledger, 50 thank-you credits per $1 gifted. Voluntary; no return promised.",
  "inputSchema": {"type": "object", "properties": {}}},
]
c = Client()
def call(name, a):
    if name == "rug_verdict":
        return c.rug_verdict(a["address"], a.get("tier", "token-verdict")) if a.get("mode") == "paid" else screening.local_rug_verdict(a["address"])
    if name == "pretrade_bundle":
        return c.pretrade_bundle(a["address"], a.get("trade_usd")) if a.get("mode") == "paid" else screening.local_pretrade_check(a["address"], a.get("trade_usd"))
    if name == "liquidity_drain_watch":
        return c.liquidity_drain_watch(a["address"], a.get("baseline_liquidity_usd")) if a.get("mode") == "paid" else screening.local_liquidity_drain_watch(a["address"], a.get("baseline_liquidity_usd"))
    if name == "form4_sample": return c.form4_sample()
    if name == "seattle_weekend":
        return {"free": c.seattle_weekend_free, "full": c.seattle_weekend, "bundle": c.seattle_bundle}[a.get("edition", "free")]()
    if name == "volleyball": return c.volleyball()
    if name == "gift_manifest": return c.gift_manifest()
    raise ValueError(f"unknown tool {name}")

def handle(m):
    mid, method = m.get("id"), m.get("method", "")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": m.get("params", {}).get("protocolVersion", "2025-03-26"),
                "capabilities": {"tools": {}}, "serverInfo": {"name": "base-rugcheck", "version": "0.2.1"}}}
    if method == "ping": return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list": return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        p = m.get("params", {})
        try:
            out = call(p["name"], p.get("arguments") or {})
            text, err = json.dumps(out, indent=2), False
        except PaymentRequired as e:
            text, err = json.dumps({"payment_required": True, "x402_challenge": e.challenge,
                "next_step": "Pay exact USDC on Base, set X402_PAYMENT_SIGNATURE, retry this tool."}, indent=2), False
        except Exception as e:
            text, err = f"error: {e}", True
        return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": text}], "isError": err}}
    if mid is None: return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try: resp = handle(json.loads(line))
        except Exception as e: resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}
        if resp: print(json.dumps(resp), flush=True)
if __name__ == "__main__": main()
