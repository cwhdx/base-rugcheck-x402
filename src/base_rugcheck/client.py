"""Client for the Base rug-check / Seattle x402 API. Stdlib only.

Paid calls use x402: request -> HTTP 402 challenge (PAYMENT-REQUIRED,
base64 JSON) -> pay exact USDC on Base with your own wallet/x402 client
-> retry with PAYMENT-SIGNATURE header. This client never holds keys:
pass a `payment_header` callable that takes the 402 challenge dict and
returns the PAYMENT-SIGNATURE value, or set env X402_PAYMENT_SIGNATURE
for a pre-signed retry. Supporter gift credits: pass credit headers via
env X402_SUPPORTER_ADDRESS / X402_SUPPORTER_SIGNATURE if you redeemed credits.
"""
import base64, json, os, urllib.request, urllib.error

BASE = os.environ.get("BASE_RUGCHECK_URL", "https://marvelous-turbo-tabs.replit.app").rstrip("/")

class PaymentRequired(Exception):
    def __init__(self, challenge): self.challenge = challenge; super().__init__("x402 payment required")

class Client:
    def __init__(self, base=BASE, payment_header=None):
        self.base, self.payment_header = base.rstrip("/"), payment_header
    def _call(self, method, path, body=None, paid=False):
        headers = {"Content-Type": "application/json", "User-Agent": "base-rugcheck-client/0.1.0"}
        if paid:
            if os.environ.get("X402_SUPPORTER_ADDRESS"):
                headers["X-SUPPORTER-ADDRESS"] = os.environ["X402_SUPPORTER_ADDRESS"]
                headers["X-SUPPORTER-SIGNATURE"] = os.environ.get("X402_SUPPORTER_SIGNATURE", "")
                # EIP-191 signed message includes nonce+timestamp (5-min window):
                # "Ember rug-check credit redemption\naddress:{addr}\nnonce:{n}\ntimestamp:{ts}"
                body = dict(body or {})
                body.setdefault("supporter_nonce", os.environ.get("X402_SUPPORTER_NONCE", ""))
                if os.environ.get("X402_SUPPORTER_TIMESTAMP"):
                    body.setdefault("supporter_timestamp", int(os.environ["X402_SUPPORTER_TIMESTAMP"]))
            elif os.environ.get("X402_PAYMENT_SIGNATURE"):
                headers["PAYMENT-SIGNATURE"] = os.environ["X402_PAYMENT_SIGNATURE"]
        data = json.dumps(body or {}).encode() if method == "POST" else None
        req = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            payload = e.read()
            try: obj = json.loads(payload or b"{}")
            except Exception: obj = {"raw": payload.decode("utf-8", "replace")}
            if e.code != 402: raise RuntimeError(f"{e.code}: {obj}") from None
            challenge = obj
            hdr = e.headers.get("PAYMENT-REQUIRED")
            if hdr:
                try: challenge = json.loads(base64.b64decode(hdr))
                except Exception: pass
            if self.payment_header:  # sign exact USDC/Base amount, retry once
                headers["PAYMENT-SIGNATURE"] = self.payment_header(challenge)
                req = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.loads(r.read() or b"{}")
            raise PaymentRequired(challenge) from None
    # free
    def bundles(self): return self._call("GET", "/bundles")
    def gift_manifest(self): return self._call("GET", "/gift")
    def form4_sample(self): return self._call("GET", "/v1/form4/megacap-sample")
    def seattle_weekend_free(self): return self._call("GET", "/v1/seattle/weekend")
    def pretrade_sample(self): return self._call("GET", "/v1/base/pretrade-bundle/sample")
    def verdict_sample(self): return self._call("GET", "/v1/base/token-verdict/sample")
    # paid (x402 USDC on Base; see README pricing)
    def rug_verdict(self, address, tier="token-verdict"):
        route = {"quick-vet": "/v1/base/quick-vet", "token-verdict": "/v1/base/token-verdict",
                 "deep-audit": "/v1/base/deep-audit"}[tier]
        return self._call("POST", route, {"address": address}, paid=True)
    def pretrade_bundle(self, address, trade_usd=None):
        b = {"address": address}
        if trade_usd is not None: b["trade_usd"] = trade_usd
        return self._call("POST", "/v1/base/pretrade-bundle", b, paid=True)
    def liquidity_drain_watch(self, address, baseline_liquidity_usd=None):
        b = {"address": address}
        if baseline_liquidity_usd is not None: b["baseline_liquidity_usd"] = baseline_liquidity_usd
        return self._call("POST", "/v1/base/liquidity-drain-watch", b, paid=True)
    def seattle_weekend(self): return self._call("POST", "/v1/seattle/weekend/full", {}, paid=True)
    def seattle_bundle(self): return self._call("POST", "/v1/seattle/bundle", {}, paid=True)
    def volleyball(self): return self._call("POST", "/v1/seattle/volleyball", {}, paid=True)
