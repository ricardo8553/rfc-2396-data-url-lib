# rfc-2396-data-url-lib

Parses `data:` URIs into their media type and decoded byte payload, handling both base64 and percent-encoded forms.

```python
from rfc_2396_data_url_lib import parse_data_url

media_type, payload = parse_data_url("data:text/plain;base64,SGVsbG8=")
assert media_type == "text/plain;base64"
assert payload == b"Hello"

media_type, payload = parse_data_url("data:,Hello%20World")
assert media_type == "text/plain;charset=US-ASCII"
assert payload == b"Hello World"
```

## Why this exists

Data URLs are deceptively simple: everything before the first comma is the media type, and everything after is the payload. The two common encodings — base64 and percent-encoding — are easy to get subtly wrong, especially around the `;base64` parameter and whitespace. This library makes one clear decision for each ambiguity so callers can rely on the result:

- A missing media type becomes `text/plain;charset=US-ASCII`, matching the RFC 2396 recommendation.
- The `base64` flag is recognised only as a whole parameter (case-insensitive), so a media type like `application/x-base64` is treated as percent-encoded.
- Whitespace inside a base64 payload is discarded before decoding, because line-wrapped payloads are common in the wild.

## Edge cases

Percent-decoding is performed by `urllib.parse.unquote_to_bytes`, which leaves unescaped characters as UTF-8 bytes. This means `data:,é` yields `b'\xc3\xa9'`, not `b'\xe9'`. If you need a different interpretation, decode the resulting bytes yourself.

Malformed base64 raises `DataUrlError` (a subclass of `ValueError`). A missing `data:` scheme or a missing comma also raises `DataUrlError`.

## Performance

The window keeps a bounded buffer, so `push` is constant time and memory does not
grow with the length of the stream. `peak` and `trough` are linear in the window
size, which is the trade that keeps `push` cheap.

