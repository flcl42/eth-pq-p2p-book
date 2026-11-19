Giulio2002 | 2026-03-04 03:20:34 UTC | #1

Add SSZ rest for engine API

–

Discussion topic for EIP-8177

#### Update Log

* 2026-2-3: initial draft

#### External Reviews

#### None as of 2026-2-3.

-------------------------

SamWilsn | 2026-03-10 16:49:30 UTC | #2

`application/octet-stream` is an extremely general media type. We don't use `text/plain` for JSON, and I don't think we should use `octet-stream` for SSZ.

-------------------------

Giulio2002 | 2026-03-19 19:54:23 UTC | #3

we do already in the beacon API it is actually a standard for Ethereum already

-------------------------

SamWilsn | 2026-03-31 17:17:58 UTC | #4

Then that's a mistake in the beacon API and it should be fixed too :upside_down_face:

-------------------------

