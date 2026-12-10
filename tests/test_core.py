"""Tests for the encoding and decoding service layer."""

import base64
import random

import pytest

from base64tool.core import WRAP_COLUMNS, DecodeError, decode, encode


def _deterministic_bytes(length):
    generator = random.Random(1234)
    return bytes(generator.getrandbits(8) for _ in range(length))


ROUND_TRIP_SAMPLES = [
    b"",
    b"f",
    b"fo",
    b"foo",
    b"hello world",
    b"\x00\x00\x00",
    b"\xff" * 100,
    bytes(range(256)),
    _deterministic_bytes(257),
]


@pytest.mark.parametrize("data", ROUND_TRIP_SAMPLES, ids=repr)
def test_encode_then_decode_round_trips(data):
    assert decode(encode(data)) == data


@pytest.mark.parametrize("data", ROUND_TRIP_SAMPLES, ids=repr)
def test_decode_accepts_bytes_input(data):
    assert decode(encode(data).encode("ascii")) == data


def test_encoded_content_matches_stdlib():
    data = bytes(range(256))
    assert "".join(encode(data).splitlines()) == base64.b64encode(data).decode("ascii")


def test_encode_wraps_every_line_at_76_columns():
    text = encode(bytes(range(256)))
    lines = text.splitlines()
    assert len(lines) == 5
    assert all(len(line) == WRAP_COLUMNS for line in lines[:-1])
    assert 0 < len(lines[-1]) <= WRAP_COLUMNS


def test_encode_ends_with_exactly_one_newline():
    text = encode(b"hello world")
    assert text.endswith("\n")
    assert not text.endswith("\n\n")


def test_encode_empty_input_is_empty():
    assert encode(b"") == ""


def test_encode_wrap_boundary():
    # 57 bytes -> exactly 76 characters (one full line).
    assert len(encode(b"x" * 57).splitlines()) == 1
    # 58 bytes -> 80 characters, so the line splits after 76.
    lines = encode(b"x" * 58).splitlines()
    assert [len(line) for line in lines] == [76, 4]


def test_encode_custom_wrap_width():
    data = b"hello world"
    lines = encode(data, wrap=10).splitlines()
    assert [len(line) for line in lines] == [10, 6]
    assert "".join(lines) == base64.b64encode(data).decode("ascii")


def test_encode_wrap_zero_disables_wrapping():
    text = encode(bytes(range(256)), wrap=0)
    assert text == base64.b64encode(bytes(range(256))).decode("ascii") + "\n"


def test_encode_accepts_bytearray():
    assert encode(bytearray(b"hello")) == encode(b"hello")


def test_encode_rejects_str():
    with pytest.raises(TypeError, match="bytes"):
        encode("not bytes")


def test_decode_ignores_whitespace():
    assert decode(" aGVs\nbG8=\t\r\n") == b"hello"


def test_decode_empty_input():
    assert decode("") == b""
    assert decode(b"") == b""


def test_decode_rejects_other_types():
    with pytest.raises(TypeError, match="str or bytes"):
        decode(123)


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        ("!!!!", "alphabet"),
        ("aGVsbG8!", "alphabet"),
        ("aGVs bG8$", "alphabet"),
        ("A===", "padding"),
        ("AA=A", "padding"),
        ("=AAA", "padding"),
        ("aGVsbG8==", "length"),
        ("abc", "length"),
        ("abcde", "length"),
        ("abcd=", "length"),
        ("aGVsbG8", "length"),
    ],
)
def test_decode_invalid_input_names_position_class(text, kind):
    with pytest.raises(DecodeError) as excinfo:
        decode(text)
    assert excinfo.value.kind == kind
    assert kind in str(excinfo.value)


def test_decode_alphabet_error_reports_position():
    with pytest.raises(DecodeError) as excinfo:
        decode("ab!d")
    assert excinfo.value.kind == "alphabet"
    assert "position 2" in str(excinfo.value)


def test_decode_non_ascii_bytes_is_alphabet_error():
    with pytest.raises(DecodeError) as excinfo:
        decode(b"aGVsbG8\xff")
    assert excinfo.value.kind == "alphabet"


def test_decode_accepts_unwrapped_and_wrapped_equivalently():
    data = _deterministic_bytes(200)
    assert decode(encode(data, wrap=0)) == decode(encode(data)) == data


def test_decode_error_is_a_value_error():
    with pytest.raises(ValueError):
        decode("abc")
