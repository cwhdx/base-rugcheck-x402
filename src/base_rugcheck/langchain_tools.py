"""LangChain tools (optional dep: langchain-core). Paid tools return the
x402 challenge JSON instead of raising, so the agent can pay and retry."""
import json
from .client import Client, PaymentRequired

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
        StructuredTool.from_function(_wrap(c.rug_verdict), name="rug_verdict",
            description="Base token rug/honeypot verdict (quick-vet $0.005 / token-verdict $0.01 / deep-audit $0.04, x402 USDC). Not financial advice."),
        StructuredTool.from_function(_wrap(c.pretrade_bundle), name="pretrade_bundle",
            description="Pre-trade safety bundle $0.04 x402: verdict + exit estimate + concentration + hard gates."),
        StructuredTool.from_function(_wrap(c.liquidity_drain_watch), name="liquidity_drain_watch",
            description="Liquidity drain check vs baseline, $0.01 x402."),
        StructuredTool.from_function(_wrap(c.form4_sample), name="form4_sample",
            description="Free megacap SEC Form 4 insider buys/sells sample. No recommendations."),
        StructuredTool.from_function(_wrap(c.seattle_weekend_free), name="seattle_weekend",
            description="Free Seattle/West Seattle weekend digest."),
        StructuredTool.from_function(_wrap(c.gift_manifest), name="gift_manifest",
            description="Gift tiers + supporter credits manifest (50 credits per $1 gifted)."),
    ]
