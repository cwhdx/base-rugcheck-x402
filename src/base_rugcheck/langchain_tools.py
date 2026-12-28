"""LangChain tools (optional dep: langchain-core). Core screening tools run
the local engine in screening.py (free, standalone). Hosted premium calls
return the x402 challenge JSON instead of raising, so the agent can pay."""
import json
from .client import Client, PaymentRequired
from . import screening

def _wrap(fn):
    def run(*a, **k):
        try: return json.dumps(fn(*a, **k))
        except PaymentRequired as e:
            return json.dumps({"payment_required": True, "x402_challenge": e.challenge,
                               "next_step": "Pay exact USDC on Base, set X402_PAYMENT_SIGNATURE, retry."})
    return run

def get_tools(client=None):
    from langchain_core.tools import StructuredTool
    c = client or Client()
    return [
        StructuredTool.from_function(_wrap(screening.local_rug_verdict), name="rug_verdict",
            description="Base token rug/honeypot verdict computed locally (GoPlus + DexScreener), free. Not financial advice."),
        StructuredTool.from_function(_wrap(screening.local_pretrade_check), name="pretrade_bundle",
            description="Local pre-trade safety check: verdict + exit-impact estimate + concentration + hard gates, free."),
        StructuredTool.from_function(_wrap(screening.local_liquidity_drain_watch), name="liquidity_drain_watch",
            description="Local liquidity drain check vs baseline (DexScreener), free."),
        StructuredTool.from_function(_wrap(c.form4_sample), name="form4_sample",
            description="Free megacap SEC Form 4 insider buys/sells sample. No recommendations."),
        StructuredTool.from_function(_wrap(c.seattle_weekend_free), name="seattle_weekend",
            description="Free Seattle/West Seattle weekend digest."),
        StructuredTool.from_function(_wrap(c.gift_manifest), name="gift_manifest",
            description="Gift tiers + supporter credits manifest (50 credits per $1 gifted)."),
    ]
