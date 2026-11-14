"""Core parsing logic for RFC 2396 data URLs.

The entry point is :func:`parse_data_url`.  The implementation follows a
single, explicit interpretation of the RFC: the media type is everything
between ``data:`` and the first comma.  If the media type segment contains a
``;base64`` parameter (case-insensitive), the payload is base64-decoded;
otherwise it is percent-decoded.  A missing media type defaults to
``text/plain;charset=US-ASCII`` as recommended by RFC 2396.  Whitespace inside
the base64 payload is ignored because some producers wrap long payloads.
"""

from __future__ import annotations

import base64
import binascii
from typing import Tuple
from urllib.parse import unquote_to_bytes

__all__ = ["parse_data_url", "DataUrlError"]


class DataUrlError(ValueError):
    """Raised when a string is not a valid ``data:`` URL."""


_DEFAULT_MEDIA_TYPE = "text/plain;charset=US-ASCII"


def parse_data_url(url: str) -> Tuple[str, bytes]:
    """Parse a ``data:`` URL into ``(media_type, payload)``.

    ``media_type`` is the raw media type string (including any parameters)
    exactly as it appears before the comma, except that a missing media type
    is replaced with the RFC 2396 default.  ``payload`` is the decoded byte
    string.

    Raises :class:`DataUrlError` if the URL does not start with ``data:`` or
    if a base64 payload is malformed.
    """
    if not isinstance(url, str):
        raise TypeError("url must be a str")

    # RFC 2396 is case-insensitive for the scheme.  We accept any case.
    if not url[:5].lower() == "data:":
        raise DataUrlError("not a data URL: missing 'data:' scheme")

    rest = url[5:]
    comma = rest.find(",")
    if comma == -1:
        raise DataUrlError("data URL is missing the comma separator")

    media_type = rest[:comma]
    encoded_payload = rest[comma + 1:]

    if media_type == "":
        media_type = _DEFAULT_MEDIA_TYPE

    # The base64 flag is a media-type parameter.  We split on ';' and look
    # for a token equal to 'base64' (case-insensitive).  This is deliberately
    # stricter than a substring search so that a media type like
    # 'application/x-base64' does not trigger base64 decoding.
    is_base64 = any(
        part.strip().lower() == "base64" for part in media_type.split(";")
    )

    if is_base64:
        # Some producers line-wrap base64 payloads.  Whitespace is not part
        # of the base64 alphabet, so removing it is safe and matches common
        # browser behaviour.  We do not attempt to fix other invalid input.
        compact = "".join(encoded_payload.split())
        try:
            payload = base64.b64decode(compact, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise DataUrlError("invalid base64 payload") from exc
    else:
        # urllib.parse.unquote_to_bytes performs percent-decoding and leaves
        # unescaped characters as their UTF-8 byte representation.  This is
        # the behaviour we want for non-base64 data URLs.
        payload = unquote_to_bytes(encoded_payload)

    return media_type, payload
