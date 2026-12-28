"""CrewAI tools (optional dep: crewai). Core screening runs the local
engine in screening.py (free, standalone)."""
import json
from .client import Client, PaymentRequired
from .langchain_tools import _wrap
from . import screening

def get_tools(client=None):
    from crewai.tools import tool
    c = client or Client()

    @tool("rug_verdict")
    def rug_verdict(address: str) -> str:
        """Base token rug/honeypot verdict computed locally, free. Not financial advice."""
        return _wrap(screening.local_rug_verdict)(address)

    @tool("pretrade_bundle")
    def pretrade_bundle(address: str) -> str:
        """Local pre-trade safety check: verdict + gates + exit-impact estimate, free."""
        return _wrap(screening.local_pretrade_check)(address)

    @tool("form4_sample")
    def form4_sample() -> str:
        """Free megacap SEC Form 4 insider buys/sells sample."""
        return _wrap(c.form4_sample)()

    @tool("seattle_weekend")
    def seattle_weekend() -> str:
        """Free Seattle weekend digest."""
        return _wrap(c.seattle_weekend_free)()

    return [rug_verdict, pretrade_bundle, form4_sample, seattle_weekend]
