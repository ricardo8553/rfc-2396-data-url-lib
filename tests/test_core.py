import unittest

from rfc_2396_data_url_lib import parse_data_url
from rfc_2396_data_url_lib.core import DataUrlError


class ParseDataUrlTests(unittest.TestCase):
    def test_plain_text_media_type(self):
        media_type, payload = parse_data_url("data:text/plain,Hello%20World")
        self.assertEqual(media_type, "text/plain")
        self.assertEqual(payload, b"Hello World")

    def test_default_media_type_when_omitted(self):
        media_type, payload = parse_data_url("data:,Hello")
        self.assertEqual(media_type, "text/plain;charset=US-ASCII")
        self.assertEqual(payload, b"Hello")

    def test_base64_payload(self):
        media_type, payload = parse_data_url("data:text/plain;base64,SGVsbG8=")
        self.assertEqual(media_type, "text/plain;base64")
        self.assertEqual(payload, b"Hello")

    def test_base64_flag_is_case_insensitive(self):
        media_type, payload = parse_data_url("data:text/plain;BASE64,SGVsbG8=")
        self.assertEqual(media_type, "text/plain;BASE64")
        self.assertEqual(payload, b"Hello")

    def test_base64_flag_with_extra_parameters(self):
        media_type, payload = parse_data_url(
            "data:text/plain;charset=utf-8;base64,SGVsbG8="
        )
        self.assertEqual(media_type, "text/plain;charset=utf-8;base64")
        self.assertEqual(payload, b"Hello")

    def test_base64_payload_with_whitespace(self):
        media_type, payload = parse_data_url(
            "data:text/plain;base64,SGVs\n bG8="
        )
        self.assertEqual(media_type, "text/plain;base64")
        self.assertEqual(payload, b"Hello")

    def test_percent_encoded_binary(self):
        media_type, payload = parse_data_url("data:application/octet-stream,%00%01%FF")
        self.assertEqual(media_type, "application/octet-stream")
        self.assertEqual(payload, b"\x00\x01\xff")

    def test_percent_encoded_utf8(self):
        media_type, payload = parse_data_url("data:text/plain,%E2%82%AC")
        self.assertEqual(media_type, "text/plain")
        self.assertEqual(payload, "\u20ac".encode("utf-8"))

    def test_empty_payload(self):
        media_type, payload = parse_data_url("data:text/plain,")
        self.assertEqual(media_type, "text/plain")
        self.assertEqual(payload, b"")

    def test_missing_scheme_raises(self):
        with self.assertRaises(DataUrlError):
            parse_data_url("http://example.com")

    def test_missing_comma_raises(self):
        with self.assertRaises(DataUrlError):
            parse_data_url("data:text/plain")

    def test_invalid_base64_raises(self):
        with self.assertRaises(DataUrlError):
            parse_data_url("data:text/plain;base64,!!!")

    def test_media_type_that_looks_like_base64_but_is_not(self):
        # 'base64' must be a standalone parameter, not a substring.
        media_type, payload = parse_data_url("data:application/x-base64,abc")
        self.assertEqual(media_type, "application/x-base64")
        self.assertEqual(payload, b"abc")


if __name__ == "__main__":
    unittest.main()
