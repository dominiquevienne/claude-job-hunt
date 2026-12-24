#!/usr/bin/env python3
"""Supply an intermediate certificate a server forgot to send. Issue #104.

**`empleate.gob.es` sends its leaf and nothing else.** Measured 2026-09-03:

    openssl s_client   ->  0 s:CN=*.empleate.gob.es      (and no 1 s:)
                           Verify return code: 21 (unable to verify the
                           first certificate)
    urllib             ->  CERTIFICATE_VERIFY_FAILED, unable to get local
                           issuer certificate

**Browsers do not notice**, because they cache intermediates from other sites
and fetch the missing one from the AIA extension. So the operator has no
symptom to fix, and the plugin is the only thing that breaks.

THE RULE THIS SITS UNDER. A third party's infrastructure problem is not the
plugin's to fix. **The exception, and it is narrow: when the fault is masked
for web users — so the operator has no reason to correct it — and an
alternative exists that keeps verification intact, take the alternative.**
Supplying the missing intermediate keeps it intact entirely: the same chain is
verified, to the same root, with the same store.

**`verify=False` is never the alternative** and no wording of the request makes
it one. It does not fix this connection, it removes the check from every
connection the plugin makes.

WHAT WAS VERIFIED BEFORE THIS WAS EMBEDDED, and the name was not enough:

    the leaf's AIA names   http://crt.sectigo.com/EntrustOVTLSIssuingRSACA2.crt
    fetched                200 application/pkix-cert, 1 594 bytes
    subject                CN=Entrust OV TLS Issuing RSA CA 2
                           — identical to the leaf's issuer
    issuer                 CN=Sectigo Public Server Authentication Root R46
    `openssl verify -untrusted inter.pem leaf.pem`   ->  OK
    that root in Python's default store               ->  present, of 188

**It chains, and it was checked rather than assumed from its name.**

NARROW ON PURPOSE. `context_for()` returns `None` for every host not named in
`CHAINS`, and the caller then uses the ordinary default context. **Nothing here
widens trust globally**; the augmented store exists for these hosts only.

A SECOND HOST, 2026-12-08 (#1808). `network.techghil.mr` has the same fault and
the same four checks were made on its intermediate (see `TECHGHIL_INTERMEDIATE`).
`CHAINS` maps each host to ITS certificate, never another's.

AND IT WILL EXPIRE. Each certificate stops being valid on the date printed by
`expires()`, read **from the certificate itself** rather than from a constant
that could drift away from it. **On that day the failure must name itself** —
`shared/never-fail-silently.md` — instead of returning as an opaque
`CERTIFICATE_VERIFY_FAILED` and making somebody repeat this whole
investigation. `context_for()` raises `Expired` with the date and the AIA URL
to fetch a fresh one from.
"""

import datetime
import ssl

__all__ = ["HOSTS", "AIA_URL", "CHAINS", "LEGACY_CIPHERS", "Expired", "context_for", "expires", "check"]

# The two names the certificate covers and the adapter reads. **A set, not a
# suffix match**: `notempleate.gob.es` must not pick this up.
AIA_URL = "http://crt.sectigo.com/EntrustOVTLSIssuingRSACA2.crt"

INTERMEDIATE = """\
-----BEGIN CERTIFICATE-----
MIIGNjCCBB6gAwIBAgIRAIIHau9WPYiNkOddhKBQHE0wDQYJKoZIhvcNAQEMBQAw
XzELMAkGA1UEBhMCR0IxGDAWBgNVBAoTD1NlY3RpZ28gTGltaXRlZDE2MDQGA1UE
AxMtU2VjdGlnbyBQdWJsaWMgU2VydmVyIEF1dGhlbnRpY2F0aW9uIFJvb3QgUjQ2
MB4XDTI0MTIxMTAwMDAwMFoXDTI3MTIxMDIzNTk1OVowUTELMAkGA1UEBhMCQ0Ex
GDAWBgNVBAoTD0VudHJ1c3QgTGltaXRlZDEoMCYGA1UEAxMfRW50cnVzdCBPViBU
TFMgSXNzdWluZyBSU0EgQ0EgMjCCAaIwDQYJKoZIhvcNAQEBBQADggGPADCCAYoC
ggGBAKo4ANoGIiqBGhTl3Wb2KYyxA/2xdrUR6VP+yFWqlm6BKHKib/XHiiE8UmZO
iUQzSWNXKWNRwuVrzq1gzFKLfU8FiV9rCRd+uW5JpzxLVO7Ojzpxj6/9P3oYpiO6
3T51mxqiEv9c2wKrO8aY3d4v/FnzTcbytQI2W4a2vKq+ZV/61Ph3+a26Y16KJMWg
LKKeRNEsOxoa/qr7ro8T0/6CzQhxKnVeuJMsOiVV45WqhFmUUx0FOFbH9wbPG7Fj
ddpkHGUxtdy433BVKvnwbemXDCHy+L1PhidcX3k+vYYD4xbuC3xApQcNBahpn6pG
9AGbbs5vjvs7LAFkewYG+NYH3JcF4f5sPhOFwlEoivxro57coEWzvIheq3dp8U3r
/8GyeK6cWK0fp+0w0JhckdKzMUo0Fxi2dlXsmcRch/Borkh9PXv3NGzs5/gmOYcO
Pa+46gyrlSHr4t7miFahk0Fpii8kBIZ1fBS/J0O4s85e9zgfMhZv0W5A2reGQQjB
9JFO/QIDAQABo4IBeTCCAXUwHwYDVR0jBBgwFoAUVnNYZJX5khqwEioEYnmhQBWI
IUkwHQYDVR0OBBYEFBfRrwB0+VX7UjfYhHYLWxKKUFrFMA4GA1UdDwEB/wQEAwIB
hjASBgNVHRMBAf8ECDAGAQH/AgEAMB0GA1UdJQQWMBQGCCsGAQUFBwMBBggrBgEF
BQcDAjATBgNVHSAEDDAKMAgGBmeBDAECAjBUBgNVHR8ETTBLMEmgR6BFhkNodHRw
Oi8vY3JsLnNlY3RpZ28uY29tL1NlY3RpZ29QdWJsaWNTZXJ2ZXJBdXRoZW50aWNh
dGlvblJvb3RSNDYuY3JsMIGEBggrBgEFBQcBAQR4MHYwTwYIKwYBBQUHMAKGQ2h0
dHA6Ly9jcnQuc2VjdGlnby5jb20vU2VjdGlnb1B1YmxpY1NlcnZlckF1dGhlbnRp
Y2F0aW9uUm9vdFI0Ni5wN2MwIwYIKwYBBQUHMAGGF2h0dHA6Ly9vY3NwLnNlY3Rp
Z28uY29tMA0GCSqGSIb3DQEBDAUAA4ICAQBP/UQxKHBFQTfLCE6B7MkHDnFHqMlk
3boabJl0VxzIyLvMcgY6MVUwG0tOw/0aOPxKMwGTUQ+Mbj06XFQ9zwHP1rWpiGW3
SiJRhsGRY8BXTrU4l34Ysb30q77mTdjLXJfClBXRnVB0Gj/3eQmIIUSG16yjRKm4
g4MMXBK66Egq1VFHDvlSRRwZtiYzgXyv6umJMmtDtWqeyYXK5N1XGQ7UdlPUEpf5
/TI7zsFIR2PpgFmfedXReAtkwfiuwu2lVP5FcUMl9ZJyqSacV0Jd4PXkWKkcIWCb
a5KhD7TCCSyiLQWAbZLBG7TX+HBAaIAuCWPG5CaSK2H5qtIUlkrsw7keWBxW1Q6L
/j8N7vqb5KRAEDeBWIx9u5OqGORvRSo6FqZ7rq4opmXCMgLhJx4Cojccoj0i+p8o
Rfz32Yag1NPGBII2YNvgSbGKcDlpdxtvoKDPXnYn/2KBrJfCssWVadI83XbNc+n+
fdSupnjRzPY0KHx+V0glh3Qx14hYaGFJ0v4Of+kbrUyoHA1Ex5Lb0pZUU6vawIST
2X2bIDtDwJwObKgRRYPwUg+bo1Tp3/JL8uoYfb4ibbQHkMjYgGaartCpFeEZZbHa
ZIT+D2OnrLUsZuM4N5slfyi42i3NVnhmmduazaexMoWDATwL/8v2FH2t5Zrz7l++
qBfllYs4GyW26A==
-----END CERTIFICATE-----
"""


# #1808, measured 2026-12-08: `network.techghil.mr` (TECHGHIL, Mauritania's national employment
# agency) sends its leaf TWICE and no intermediate — `openssl s_client`: «Verify return code:
# 21». The leaf's AIA names the URL below; fetched (200, application/pkix-cert, 1 616 B), its
# subject «Sectigo Public Server Authentication CA DV R36» is the leaf's issuer, its issuer
# «…Root R46» is in Python's default store, and `openssl verify -untrusted inter.pem leaf.pem`
# answered OK. **Checked, not assumed from the name** — the same four checks as #104.
TECHGHIL_AIA_URL = "http://crt.sectigo.com/SectigoPublicServerAuthenticationCADVR36.crt"
TECHGHIL_INTERMEDIATE = """\
-----BEGIN CERTIFICATE-----
MIIGTDCCBDSgAwIBAgIQOXpmzCdWNi4NqofKbqvjsTANBgkqhkiG9w0BAQwFADBf
MQswCQYDVQQGEwJHQjEYMBYGA1UEChMPU2VjdGlnbyBMaW1pdGVkMTYwNAYDVQQD
Ey1TZWN0aWdvIFB1YmxpYyBTZXJ2ZXIgQXV0aGVudGljYXRpb24gUm9vdCBSNDYw
HhcNMjEwMzIyMDAwMDAwWhcNMzYwMzIxMjM1OTU5WjBgMQswCQYDVQQGEwJHQjEY
MBYGA1UEChMPU2VjdGlnbyBMaW1pdGVkMTcwNQYDVQQDEy5TZWN0aWdvIFB1Ymxp
YyBTZXJ2ZXIgQXV0aGVudGljYXRpb24gQ0EgRFYgUjM2MIIBojANBgkqhkiG9w0B
AQEFAAOCAY8AMIIBigKCAYEAljZf2HIz7+SPUPQCQObZYcrxLTHYdf1ZtMRe7Yeq
RPSwygz16qJ9cAWtWNTcuICc++p8Dct7zNGxCpqmEtqifO7NvuB5dEVexXn9RFFH
12Hm+NtPRQgXIFjx6MSJcNWuVO3XGE57L1mHlcQYj+g4hny90aFh2SCZCDEVkAja
EMMfYPKuCjHuuF+bzHFb/9gV8P9+ekcHENF2nR1efGWSKwnfG5RawlkaQDpRtZTm
M64TIsv/r7cyFO4nSjs1jLdXYdz5q3a4L0NoabZfbdxVb+CUEHfB0bpulZQtH1Rv
38e/lIdP7OTTIlZh6OYL6NhxP8So0/sht/4J9mqIGxRFc0/pC8suja+wcIUna0HB
pXKfXTKpzgis+zmXDL06ASJf5E4A2/m+Hp6b84sfPAwQ766rI65mh50S0Di9E3Pn
2WcaJc+PILsBmYpgtmgWTR9eV9otfKRUBfzHUHcVgarub/XluEpRlTtZudU5xbFN
xx/DgMrXLUAPaI60fZ6wA+PTAgMBAAGjggGBMIIBfTAfBgNVHSMEGDAWgBRWc1hk
lfmSGrASKgRieaFAFYghSTAdBgNVHQ4EFgQUaMASFhgOr872h6YyV6NGUV3LBycw
DgYDVR0PAQH/BAQDAgGGMBIGA1UdEwEB/wQIMAYBAf8CAQAwHQYDVR0lBBYwFAYI
KwYBBQUHAwEGCCsGAQUFBwMCMBsGA1UdIAQUMBIwBgYEVR0gADAIBgZngQwBAgEw
VAYDVR0fBE0wSzBJoEegRYZDaHR0cDovL2NybC5zZWN0aWdvLmNvbS9TZWN0aWdv
UHVibGljU2VydmVyQXV0aGVudGljYXRpb25Sb290UjQ2LmNybDCBhAYIKwYBBQUH
AQEEeDB2ME8GCCsGAQUFBzAChkNodHRwOi8vY3J0LnNlY3RpZ28uY29tL1NlY3Rp
Z29QdWJsaWNTZXJ2ZXJBdXRoZW50aWNhdGlvblJvb3RSNDYucDdjMCMGCCsGAQUF
BzABhhdodHRwOi8vb2NzcC5zZWN0aWdvLmNvbTANBgkqhkiG9w0BAQwFAAOCAgEA
YtOC9Fy+TqECFw40IospI92kLGgoSZGPOSQXMBqmsGWZUQ7rux7cj1du6d9rD6C8
ze1B2eQjkrGkIL/OF1s7vSmgYVafsRoZd/IHUrkoQvX8FZwUsmPu7amgBfaY3g+d
q1x0jNGKb6I6Bzdl6LgMD9qxp+3i7GQOnd9J8LFSietY6Z4jUBzVoOoz8iAU84OF
h2HhAuiPw1ai0VnY38RTI+8kepGWVfGxfBWzwH9uIjeooIeaosVFvE8cmYUB4TSH
5dUyD0jHct2+8ceKEtIoFU/FfHq/mDaVnvcDCZXtIgitdMFQdMZaVehmObyhRdDD
4NQCs0gaI9AAgFj4L9QtkARzhQLNyRf87Kln+YU0lgCGr9HLg3rGO8q+Y4ppLsOd
unQZ6ZxPNGIfOApbPVf5hCe58EZwiWdHIMn9lPP6+F404y8NNugbQixBber+x536
WrZhFZLjEkhp7fFXf9r32rNPfb74X/U90Bdy4lzp3+X1ukh1BuMxA/EEhDoTOS3l
7ABvc7BYSQubQ2490OcdkIzUh3ZwDrakMVrbaTxUM2p24N6dB+ns2zptWCva6jzW
r8IWKIMxzxLPv5Kt3ePKcUdvkBU/smqujSczTzzSjIoR5QqQA6lN1ZRSnuHIWCvh
JEltkYnTAH41QJ6SAWO66GrrUESwN/cgZzL4JLEqz1Y=
-----END CERTIFICATE-----
"""

# **Each host to ITS intermediate, by exact name.** A table of names, never a suffix match:
# `notempleate.gob.es`, and `techghil.mr` itself (another server, behind another CDN), get
# nothing.
CHAINS = {
    "empleate.gob.es": (INTERMEDIATE, AIA_URL),
    "www.empleate.gob.es": (INTERMEDIATE, AIA_URL),
    "network.techghil.mr": (TECHGHIL_INTERMEDIATE, TECHGHIL_AIA_URL),
    "www.network.techghil.mr": (TECHGHIL_INTERMEDIATE, TECHGHIL_AIA_URL),
}
HOSTS = frozenset(CHAINS)

# **Q92, the owner's decision of 2026-12-24, verbatim « ok pour a » (#2807).** `merkava.mrp.gov.il`, the
# Israeli Civil Service Commission's job site, offers ONE cipher: `AES128-SHA` (TLS 1.2, RSA key exchange,
# no forward secrecy), measured 2026-12-23 with `openssl s_client` and Python's own `ssl`. Python's default
# context excludes it, so every request failed with `TLS_ALERT_HANDSHAKE_FAILURE`. **Accepted for that host
# alone, by exact name — never a suffix, never a second host by analogy.** The context keeps certificate and
# host-name verification exactly as the default; only the cipher list changes, to that one cipher, at TLS 1.2.
# No credential and no personal data is ever sent to this host: it serves public job adverts.
LEGACY_CIPHERS = {
    "merkava.mrp.gov.il": "AES128-SHA",
}


class Expired(Exception):
    """The embedded certificate is past its validity. Named, never silent."""


def expires(host="empleate.gob.es"):
    """`notAfter` of the certificate embedded for `host`, read from the certificate.

    Public API only — `load_verify_locations(cadata=...)` then
    `get_ca_certs()`. **A constant written beside the PEM would be a second
    source of truth**, and this repository spent a day on fields that drifted
    from what they described.
    """
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.load_verify_locations(cadata=CHAINS[host][0])
    got = ctx.get_ca_certs()[0]["notAfter"]
    return datetime.datetime.strptime(got, "%b %d %H:%M:%S %Y %Z").replace(
        tzinfo=datetime.timezone.utc)


def context_for(host, now=None):
    """An SSL context for `host`, or **`None` — meaning use the default.**

    `None` is not a failure: it is *this host needs nothing special*, which is
    every host not named in `CHAINS`.
    """
    if host in LEGACY_CIPHERS:
        ctx = ssl.create_default_context()          # verification untouched: CERT_REQUIRED, check_hostname
        ctx.maximum_version = ssl.TLSVersion.TLSv1_2
        ctx.set_ciphers(LEGACY_CIPHERS[host])
        return ctx
    if host not in CHAINS:
        return None
    pem, aia = CHAINS[host]
    when = now or datetime.datetime.now(datetime.timezone.utc)
    end = expires(host)
    if when > end:
        raise Expired(
            f"the intermediate certificate embedded for {host} expired on "
            f"{end:%Y-%m-%d}. **This is not a new TLS fault and not a "
            f"change at the operator**: {host} has always sent its leaf alone "
            f"and relied on clients fetching the issuer themselves. Fetch the "
            f"current one from the AIA URL the leaf publishes — {aia} — "
            f"check that it verifies the leaf (`openssl verify -untrusted`), "
            f"and replace the block in `_tls.py`. **Do not disable "
            f"verification**: that removes the check from every connection "
            f"this plugin makes, and it would not fix this one.")
    ctx = ssl.create_default_context()
    # **Added to the store for this host only.** The cost, stated: the
    # intermediate is then trusted directly rather than through its root, so a
    # future distrust of it by that root would not reach us. That is why
    # `check()` exists and why `CHAINS` names hosts one by one.
    ctx.load_verify_locations(cadata=pem)
    return ctx


def check():
    """What to run when this looks wrong: the facts, not a verdict. The first
    host's keys stay at the top level (empleate, #104); every host is in `chains`."""
    now = datetime.datetime.now(datetime.timezone.utc)
    chains = {}
    for host in sorted(CHAINS):
        end = expires(host)
        chains[host] = {"expires": f"{end:%Y-%m-%d}", "days_left": (end - now).days,
                        "aia_url": CHAINS[host][1]}
    first = chains["empleate.gob.es"]
    return {"hosts": sorted(HOSTS), "expires": first["expires"],
            "days_left": first["days_left"], "aia_url": AIA_URL, "chains": chains,
            "note": ("re-fetch from `aia_url` and verify with "
                     "`openssl verify -untrusted <new> <leaf>` before "
                     "replacing the embedded block")}
