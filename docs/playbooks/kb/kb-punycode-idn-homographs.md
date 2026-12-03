# KB: punycode and IDN homograph domains

## What it is

Internationalised domain names (IDN) can contain non-Latin characters. Some
of these characters look like Latin letters: the Cyrillic "а" looks almost
the same as the Latin "a". Attackers register such names so that a link
appears to point to a trusted domain. In DNS and in raw headers these names
are stored in punycode, which starts with the prefix xn--.

## How to check a suspicious domain

1. Copy the domain from the raw message source, not from the rendered view.
2. If a label begins with xn-- (for example xn--exmple-cua.test), it is an
   IDN. Convert it to Unicode with the offline converter in the analysis VM.
3. Look at the Unicode code point of each character. Mixed scripts (Latin
   plus Cyrillic or Greek in one label) are a strong warning sign.
4. Compare the result with the list of protected domains in the SOC wiki.

## Actions

- Block confirmed homograph domains at the proxy and the mail gateway.
- Add them to the lookalike domain monitoring list.
- In reports, show both forms, punycode and Unicode, in defanged form.
