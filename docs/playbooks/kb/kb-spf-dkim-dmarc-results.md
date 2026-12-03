# KB: reading SPF, DKIM and DMARC results

## Where to find the results

Open the full message headers and look for the Authentication-Results header
added by our gateway (mx.corp.example). It contains three results, for
example: spf=pass smtp.mailfrom=bounce.example.net; dkim=fail
header.d=example.com; dmarc=fail header.from=example.com.

## What each result means

- SPF checks whether the sending IP (for example 198.51.100.10) is allowed by
  the envelope sender domain. It does not check the visible From address.
- DKIM checks a cryptographic signature from the domain in d=. A pass means
  the signed parts were not changed after signing.
- DMARC passes only if SPF or DKIM passes AND that domain aligns with the
  visible From domain.

## Interpreting common cases

1. All pass: the domain really sent the message. This does not mean it is
   safe; a compromised account can still send phishing.
2. SPF pass, DMARC fail: the attacker used their own envelope domain; the
   From address is probably spoofed.
3. DKIM fail after forwarding or a mailing list: often benign, because the
   body was modified on the way.
4. dmarc=none or no policy: the domain owner does not enforce DMARC, so the
   results carry less weight.

Record the three results in every triage note.
