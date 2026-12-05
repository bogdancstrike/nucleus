# `src/core/http/outbound` and webhook signing

Requests the platform makes to an address somebody typed — today, the
automation **webhook** action (`services/automation/workflows/webhook.py`).

## Where a webhook may go

* `http://` or `https://` with a host, at most 500 characters.
* **Public addresses only.** A literal private, loopback, link-local or
  metadata address (including `2130706433`, `0x7f.1`, `[::ffff:127.0.0.1]`) or
  `localhost` is refused when the rule is saved; a name is resolved when the
  webhook is sent and refused if *any* of its addresses is private. The
  connection is then made to the address that was checked, so DNS cannot
  answer "public" to the check and "private" to the connect.
* One attempt, a short timeout, and redirects are never followed: a 3xx is
  recorded as `HTTP 3xx`, not a delivery.
* `OUTBOUND_ALLOW_PRIVATE=true` turns the address check off, for a deployment
  whose receivers live on its own network.

## Signatures

When **`integrations.webhook_signing_key`** is set in `/admin/settings`
(anything other than empty or the shipped placeholder `whsec_replace_me`),
every delivery carries

```
X-Nucleus-Signature: t=1733350000,v1=5f2b…(64 hex)
```

`v1` is `HMAC-SHA256(key, "<t>." + raw_body)`, hex-encoded — the same shape as
Stripe's, so existing verifier code fits. A receiver should:

1. read the raw body bytes *before* parsing JSON;
2. split the header on `,` and `=` to get `t` and `v1`;
3. recompute the HMAC over `f"{t}.".encode() + raw_body` and compare in
   constant time;
4. refuse a `t` more than ~5 minutes from its own clock (a replay).

```python
import hashlib, hmac, time

def verify(key: str, body: bytes, header: str, tolerance: int = 300) -> bool:
    parts = dict(p.split("=", 1) for p in header.split(",") if "=" in p)
    t = int(parts.get("t", "0"))
    if abs(time.time() - t) > tolerance:
        return False
    expected = hmac.new(key.encode(), f"{t}.".encode() + body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, parts.get("v1", ""))
```

(`services/automation/workflows/signing.verify` is the same function.) With no
key configured, no signature header is sent. Rotating the key takes effect on
the next delivery; there is no overlap window, so update receivers first.
