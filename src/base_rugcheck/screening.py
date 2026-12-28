"""Local Base token screening implementation (the server logic in this repo).

This module is the actual screening engine behind the MCP tools. It runs
entirely in this process: it queries two public data APIs directly
(GoPlus token-security for Base chain 8453, and DexScreener token pairs)
and computes the verdict, risk score, holder concentration, liquidity and
pre-trade gates locally. No paid remote call, no API key, no wallet.

The hosted x402 API is a separate optional premium service (deep-audit /
pretrade bundle with exit-route quotes); these local tools work standalone
without it.

Data screen only; not financial advice, no safety guarantee. Missing data
fails closed (unknowns raise risk / block gates), never silently passes.
"""
import json
import re
import urllib.request

GOPLUS_URL = "https://api.gopluslabs.io/api/v1/token_security/8453?contract_addresses={addr}"
DEXSCREENER_URL = "https://api.dexscreener.com/latest/dex/tokens/{addr}"
ADDR_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
DISCLAIMER = ("Automated data screen computed locally from GoPlus + DexScreener "
              "public data. Not financial advice; no verdict guarantees safety.")


def _fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "base-rugcheck/0.2.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"{}")


def _f(v, default=None):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _flag(v):
    """GoPlus flags are '1'/'0' strings; return True/False/None(unknown)."""
    if v in ("1", 1, True):
        return True
    if v in ("0", 0, False):
        return False
    return None


def fetch_goplus(address, fetch=_fetch_json):
    data = fetch(GOPLUS_URL.format(addr=address.lower()))
    result = (data or {}).get("result") or {}
    # GoPlus keys results by lowercased contract address.
    return result.get(address.lower()) or next(iter(result.values()), None)


def fetch_dex_pairs(address, fetch=_fetch_json):
    data = fetch(DEXSCREENER_URL.format(addr=address))
    pairs = (data or {}).get("pairs") or []
    return [p for p in pairs if (p.get("chainId") or "").lower() == "base"]


def holder_concentration(goplus):
    holders = (goplus or {}).get("holders") or []
    pcts = sorted((_f(h.get("percent"), 0.0) * 100 for h in holders), reverse=True)
    labeled = []
    for h in holders:
        pct = _f(h.get("percent"), 0.0) * 100
        labeled.append({
            "address": h.get("address"),
            "percent": round(pct, 4),
            "is_contract": _flag(h.get("is_contract")),
            "is_locked": _flag(h.get("is_locked")),
            "tag": h.get("tag") or None,
        })
    labeled.sort(key=lambda h: h["percent"], reverse=True)
    unlabeled = [h for h in labeled if not h["tag"] and not h["is_contract"]]
    return {
        "holder_count": int(_f((goplus or {}).get("holder_count"), 0) or 0) or None,
        "top1_percent": round(pcts[0], 4) if pcts else None,
        "top5_percent": round(sum(pcts[:5]), 4) if pcts else None,
        "top10_percent": round(sum(pcts[:10]), 4) if pcts else None,
        "largest_unlabeled_percent": round(unlabeled[0]["percent"], 4) if unlabeled else None,
        "top_holders": labeled[:10],
    }


def liquidity_summary(pairs):
    rows = []
    for p in pairs:
        liq = _f((p.get("liquidity") or {}).get("usd"), 0.0) or 0.0
        rows.append({
            "dex": p.get("dexId"),
            "pair_address": p.get("pairAddress"),
            "liquidity_usd": round(liq, 2),
            "volume_24h_usd": round(_f((p.get("volume") or {}).get("h24"), 0.0) or 0.0, 2),
            "price_usd": _f(p.get("priceUsd")),
            "market_cap_usd": _f(p.get("marketCap")) or _f(p.get("fdv")),
            "pair_created_at_ms": p.get("pairCreatedAt"),
            "url": p.get("url"),
        })
    rows.sort(key=lambda r: r["liquidity_usd"], reverse=True)
    total = round(sum(r["liquidity_usd"] for r in rows), 2)
    best = rows[0] if rows else None
    mcap = best["market_cap_usd"] if best else None
    return {
        "pair_count": len(rows),
        "total_liquidity_usd": total,
        "best_pair": best,
        "liquidity_to_mcap_ratio": round(total / mcap, 6) if mcap else None,
        "pairs": rows[:10],
    }


def score_and_verdict(goplus, conc, liq):
    """Return (risk_score 0-100, verdict, reasons[], checks{}). Fail closed."""
    reasons, checks = [], {}
    score = 0

    def add(points, key, value, reason=None):
        nonlocal score
        checks[key] = value
        if points:
            score += points
            if reason:
                reasons.append(reason)

    if goplus is None:
        add(45, "goplus_data", "missing", "No GoPlus security data for this contract (fail-closed)")
        g = {}
    else:
        checks["goplus_data"] = "present"
        g = goplus

    honeypot = _flag(g.get("is_honeypot"))
    add(60 if honeypot else (25 if honeypot is None and goplus is not None else 0),
        "is_honeypot", honeypot,
        "Honeypot flag set: token may be unsellable" if honeypot else
        ("Honeypot status unknown" if honeypot is None and goplus is not None else None))

    sell_tax = _f(g.get("sell_tax"))
    buy_tax = _f(g.get("buy_tax"))
    checks["sell_tax_percent"] = round(sell_tax * 100, 4) if sell_tax is not None else None
    checks["buy_tax_percent"] = round(buy_tax * 100, 4) if buy_tax is not None else None
    if sell_tax is not None and sell_tax >= 0.5:
        add(50, "sell_tax_extreme", True, f"Sell tax {sell_tax*100:.1f}% (>=50%)")
    elif sell_tax is not None and sell_tax > 0.1:
        add(25, "sell_tax_high", True, f"Sell tax {sell_tax*100:.1f}% (>10%)")
    elif sell_tax is not None and sell_tax > 0.05:
        add(10, "sell_tax_elevated", True, f"Sell tax {sell_tax*100:.1f}% (>5%)")

    for key, pts, label in [
        ("is_mintable", 15, "Mintable: supply can be inflated"),
        ("can_take_back_ownership", 20, "Owner can take back ownership"),
        ("owner_change_balance", 25, "Owner can change holder balances"),
        ("hidden_owner", 20, "Hidden owner present"),
        ("selfdestruct", 20, "Contract can self-destruct"),
        ("is_blacklisted", 10, "Blacklist function present"),
        ("transfer_pausable", 15, "Transfers can be paused"),
        ("slippage_modifiable", 15, "Tax/slippage modifiable by owner"),
        ("is_proxy", 8, "Proxy contract: logic can change"),
        ("external_call", 8, "External calls in transfer path"),
    ]:
        v = _flag(g.get(key))
        add(pts if v else 0, key, v, label if v else None)

    if _flag(g.get("is_open_source")) is False:
        add(15, "is_open_source", False, "Contract source not verified/open")

    top1 = conc["top1_percent"]
    if top1 is not None and top1 > 50:
        add(30, "top1_concentration", top1, f"Top holder owns {top1:.1f}% of supply")
    elif top1 is not None and top1 > 25:
        add(18, "top1_concentration", top1, f"Top holder owns {top1:.1f}% of supply")
    elif top1 is not None and top1 > 10:
        add(8, "top1_concentration", top1, f"Top holder owns {top1:.1f}% of supply")
    unlabeled = conc["largest_unlabeled_percent"]
    if unlabeled is not None and unlabeled > 25:
        add(15, "largest_unlabeled_holder", unlabeled,
            f"Largest unlabeled (non-contract) holder {unlabeled:.1f}%")

    total_liq = liq["total_liquidity_usd"]
    if liq["pair_count"] == 0:
        add(40, "dex_pairs", 0, "No Base DEX pairs found on DexScreener")
    elif total_liq < 1000:
        add(35, "liquidity_usd", total_liq, f"Total liquidity only ${total_liq:,.0f}")
    elif total_liq < 10000:
        add(22, "liquidity_usd", total_liq, f"Thin liquidity ${total_liq:,.0f}")
    elif total_liq < 20000:
        add(12, "liquidity_usd", total_liq, f"Liquidity ${total_liq:,.0f} below $20k gate")
    ratio = liq["liquidity_to_mcap_ratio"]
    if ratio is not None and ratio < 0.03:
        add(12, "liquidity_to_mcap", ratio,
            f"Liquidity/market-cap {ratio*100:.2f}% below 3% gate")

    score = max(0, min(100, score))
    hard_block = bool(honeypot) or (sell_tax is not None and sell_tax >= 0.5)
    verdict = "BLOCK" if hard_block or score >= 60 else ("CAUTION" if score >= 30 else "ALLOW")
    if not reasons:
        reasons.append("No major red flags in GoPlus/DexScreener data")
    return score, verdict, reasons, checks


def local_rug_verdict(address, fetch=_fetch_json):
    """Full local verdict: GoPlus + DexScreener fetched directly, scored here."""
    if not ADDR_RE.match(address or ""):
        raise ValueError("address must be 0x + 40 hex (Base token contract)")
    goplus = fetch_goplus(address, fetch)
    pairs = fetch_dex_pairs(address, fetch)
    conc = holder_concentration(goplus)
    liq = liquidity_summary(pairs)
    score, verdict, reasons, checks = score_and_verdict(goplus, conc, liq)
    g = goplus or {}
    return {
        "address": address.lower(),
        "chain": "base (eip155:8453)",
        "verdict": verdict,
        "risk_score": score,
        "reasons": reasons,
        "checks": checks,
        "token": {
            "name": g.get("token_name"),
            "symbol": g.get("token_symbol"),
            "total_supply": g.get("total_supply"),
            "creator_address": g.get("creator_address"),
            "owner_address": g.get("owner_address"),
        },
        "holder_concentration": conc,
        "liquidity": liq,
        "computed": "locally in this MCP server from public GoPlus + DexScreener APIs; no paid call",
        "disclaimer": DISCLAIMER,
    }


def local_pretrade_check(address, trade_usd=None, fetch=_fetch_json):
    """Local pre-trade gates + constant-product exit-impact estimate."""
    v = local_rug_verdict(address, fetch)
    liq = v["liquidity"]
    total = liq["total_liquidity_usd"]
    ratio = liq["liquidity_to_mcap_ratio"]
    unlabeled = v["holder_concentration"]["largest_unlabeled_percent"]
    checks = v["checks"]
    gates = {
        "liquidity_at_least_20k": total >= 20000,
        "liquidity_to_mcap_at_least_3pct": (ratio is not None and ratio >= 0.03),
        "not_honeypot": checks.get("is_honeypot") is False,
        "sell_tax_at_most_10pct": (checks.get("sell_tax_percent") is not None
                                   and checks["sell_tax_percent"] <= 10),
        "largest_unlabeled_holder_at_most_25pct": (unlabeled is not None and unlabeled <= 25),
        "goplus_data_present": checks.get("goplus_data") == "present",
        "verdict_not_block": v["verdict"] != "BLOCK",
    }
    # Constant-product estimate on best pair: selling $X into ~half-liquidity
    # quote side; impact ~= X / (quote_side + X). Estimate only, not a quote.
    best_liq = (liq["best_pair"] or {}).get("liquidity_usd") or 0
    quote_side = best_liq / 2
    exit_est = None
    if trade_usd and quote_side > 0:
        exit_est = {
            "trade_usd": trade_usd,
            "estimated_exit_impact_percent": round(100 * trade_usd / (quote_side + trade_usd), 4),
            "max_trade_usd_under_1pct_impact": round(quote_side * 0.01 / 0.99, 2),
            "basis": "constant-product approximation on best DexScreener pair; not a simulation or quote",
        }
    return {
        **v,
        "gates": gates,
        "gates_passed": sum(gates.values()),
        "gates_total": len(gates),
        "all_gates_pass": all(gates.values()),
        "exit_estimate": exit_est,
    }


def local_liquidity_drain_watch(address, baseline_liquidity_usd=None, fetch=_fetch_json):
    if not ADDR_RE.match(address or ""):
        raise ValueError("address must be 0x + 40 hex (Base token contract)")
    liq = liquidity_summary(fetch_dex_pairs(address, fetch))
    current = liq["total_liquidity_usd"]
    out = {"address": address.lower(), "current_liquidity_usd": current,
           "liquidity": liq, "computed": "locally from DexScreener; no paid call",
           "disclaimer": DISCLAIMER}
    if baseline_liquidity_usd:
        change = (current - baseline_liquidity_usd) / baseline_liquidity_usd * 100
        out.update({
            "baseline_liquidity_usd": baseline_liquidity_usd,
            "change_percent": round(change, 4),
            "status": "draining" if change <= -30 else ("watch" if change <= -10 else "ok"),
        })
    else:
        out["status"] = "baseline_recorded"
        out["next_step"] = "Pass this current_liquidity_usd as baseline_liquidity_usd on the next check."
    return out
