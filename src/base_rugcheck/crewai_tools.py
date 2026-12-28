"""CrewAI tools (optional dep: crewai). Same x402 challenge contract as
the LangChain wrapper: paid calls return the 402 challenge for payment."""
import json
from .client import Client, PaymentRequired
from .langchain_tools import _wrap

def get_tools(client=None):
    from crewai.tools import tool
    c = client or Client()

    @tool("rug_verdict")
    def rug_verdict(address: str, tier: str = "token-verdict") -> str:
        """Base token rug/honeypot verdict, $0.005-$0.04 x402 USDC. Not financial advice."""
        return _wrap(c.rug_verdict)(address, tier)

    @tool("pretrade_bundle")
    def pretrade_bundle(address: str) -> str:
        """Pre-trade safety bundle, $0.04 x402 USDC."""
        return _wrap(c.pretrade_bundle)(address)

    @tool("form4_sample")
    def form4_sample() -> str:
        """Free megacap SEC Form 4 insider buys/sells sample."""
        return _wrap(c.form4_sample)()

    @tool("seattle_weekend")
    def seattle_weekend() -> str:
        """Free Seattle weekend digest."""
        return _wrap(c.seattle_weekend_free)()

    return [rug_verdict, pretrade_bundle, form4_sample, seattle_weekend]
