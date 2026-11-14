"""RFC 2396 Data URL decoder.

This package provides a single public function, :func:`parse_data_url`, which
parses a ``data:`` URI into its media type and decoded byte payload.  It
supports both base64 and percent-encoded payloads as described in RFC 2396
section 3.10.
"""

from .core import parse_data_url

__all__ = ["parse_data_url"]
