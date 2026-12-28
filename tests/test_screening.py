"""Mock tests for the local screening engine (no network)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from base_rugcheck import screening  # noqa: E402

ADDR = "0x" + "ab" * 20


def fake_fetch(goplus, pairs):
    def fetch(url, timeout=20):
        if "gopluslabs" in url:
            return {"result": {ADDR: goplus} if goplus else {}}
        return {"pairs": pairs}
    return fetch


GOOD_GOPLUS = {
    "token_name": "Good", "token_symbol": "GOOD", "is_honeypot": "0",
    "buy_tax": "0", "sell_tax": "0", "is_mintable": "0",
    "is_open_source": "1", "holder_count": "5000",
    "holders": [{"address": "0x1", "percent": "0.05", "is_contract": "0", "tag": ""},
                {"address": "0x2", "percent": "0.03", "is_contract": "1", "tag": "DEX"}],
}
GOOD_PAIRS = [{"chainId": "base", "dexId": "aerodrome", "pairAddress": "0xp",
               "liquidity": {"usd": 500000}, "volume": {"h24": 10000},
               "priceUsd": "1.0", "marketCap": 5000000}]


def test_good_token_allows():
    v = screening.local_rug_verdict(ADDR, fetch=fake_fetch(GOOD_GOPLUS, GOOD_PAIRS))
    assert v["verdict"] == "ALLOW" and v["risk_score"] < 30
    assert v["holder_concentration"]["top1_percent"] == 5.0
    assert v["liquidity"]["total_liquidity_usd"] == 500000


def test_honeypot_blocks():
    g = dict(GOOD_GOPLUS, is_honeypot="1", sell_tax="0.9")
    v = screening.local_rug_verdict(ADDR, fetch=fake_fetch(g, GOOD_PAIRS))
    assert v["verdict"] == "BLOCK" and v["risk_score"] >= 60


def test_missing_data_fails_closed():
    v = screening.local_rug_verdict(ADDR, fetch=fake_fetch(None, []))
    assert v["verdict"] in ("CAUTION", "BLOCK") and v["risk_score"] >= 60


def test_pretrade_gates_and_exit():
    v = screening.local_pretrade_check(ADDR, trade_usd=1000,
                                       fetch=fake_fetch(GOOD_GOPLUS, GOOD_PAIRS))
    assert v["all_gates_pass"] and v["exit_estimate"]["estimated_exit_impact_percent"] > 0


def test_drain_watch():
    out = screening.local_liquidity_drain_watch(
        ADDR, baseline_liquidity_usd=1000000, fetch=fake_fetch(GOOD_GOPLUS, GOOD_PAIRS))
    assert out["status"] == "draining" and out["change_percent"] == -50.0


def test_bad_address_rejected():
    try:
        screening.local_rug_verdict("not-an-address", fetch=fake_fetch(GOOD_GOPLUS, GOOD_PAIRS))
        raise AssertionError("should have raised")
    except ValueError:
        pass
