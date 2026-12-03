# KB: header analysis (Received chain)

## Reading order

Every mail server that handles a message adds a Received header at the top.
So the chain is read from bottom to top: the lowest Received header is the
first hop, closest to the sender; the top one is our own gateway.

## Steps

1. Export the full headers from the .eml file.
2. List each Received header with its "from", "by" and timestamp.
3. Start from our gateway (by mx.corp.example) and move down. The first
   header written by our gateway about an outside server is the last
   trustworthy one; headers below it can be forged.
4. Note the sending IP in that trusted header, for example
   from mail.example.net [198.51.100.44].
5. Check that the timestamps move forward from bottom to top. Large gaps or
   times in the future suggest forged lines or queue delays.
6. Compare the sending IP and host with the SPF result and the From domain.

## Warning signs

- A Received line claiming to come from our internal servers but appearing
  below an external hop.
- HELO names that do not match the reverse DNS of the IP.
- Consumer or VPS address ranges for a sender that claims to be a large
  organisation.

Record the trusted sending IP in the case.
