"""Encoding and decoding logic, independent of the command line."""

from __future__ import annotations

import base64
import binascii

WRAP_COLUMNS = 76

_ALPHABET = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
)
_WHITESPACE = frozenset(" \t\r\n")


class DecodeError(ValueError):
    """Raised when input is not valid base64.

    ``kind`` names the class of the problem: ``"alphabet"`` for characters
    outside the base64 alphabet, ``"padding"`` for misplaced or wrongly sized
    ``=`` padding, and ``"length"`` for a character count that cannot be valid
    base64.
    """

    def __init__(self, kind: str, message: str) -> None:
        self.kind = kind
        super().__init__("invalid base64 (%s): %s" % (kind, message))


def encode(data: bytes, wrap: int = WRAP_COLUMNS) -> str:
    """Return *data* base64-encoded, wrapped at *wrap* columns.

    Every non-empty result ends with a newline. ``wrap <= 0`` disables
    wrapping. Empty input encodes to the empty string.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes, not %s" % type(data).__name__)
    encoded = base64.b64encode(bytes(data)).decode("ascii")
    if not encoded:
        return ""
    if wrap > 0:
        lines = [encoded[i : i + wrap] for i in range(0, len(encoded), wrap)]
        return "\n".join(lines) + "\n"
    return encoded + "\n"


def _as_text(text):
    if isinstance(text, str):
        return text
    if isinstance(text, (bytes, bytearray)):
        try:
            return bytes(text).decode("ascii")
        except UnicodeDecodeError as exc:
            raise DecodeError(
                "alphabet", "non-ASCII byte at position %d" % exc.start
            ) from None
    raise TypeError("text must be str or bytes, not %s" % type(text).__name__)


def decode(text) -> bytes:
    """Decode base64 *text* (``str`` or ASCII ``bytes``) to bytes.

    Whitespace between characters is ignored, so the wrapped output of
    :func:`encode` decodes cleanly. Raises :class:`DecodeError` describing the
    offending position class on invalid input.
    """
    text = _as_text(text)

    # Keep each character's original index so error messages point at the input.
    characters = [
        (char, index) for index, char in enumerate(text) if char not in _WHITESPACE
    ]

    for char, index in characters:
        if char != "=" and char not in _ALPHABET:
            raise DecodeError(
                "alphabet", "unexpected character %r at position %d" % (char, index)
            )

    pad_start = None
    for position, (char, _index) in enumerate(characters):
        if char == "=":
            pad_start = position
            break

    data_characters = characters
    padding = 0
    if pad_start is not None:
        data_characters = characters[:pad_start]
        padding = len(characters) - pad_start
        for char, index in characters[pad_start:]:
            if char != "=":
                raise DecodeError(
                    "padding",
                    "'=' at position %d is not followed only by '='"
                    % characters[pad_start][1],
                )
        if padding > 2:
            raise DecodeError(
                "padding", "too much padding (%d '=' characters)" % padding
            )

    if len(characters) % 4 != 0:
        raise DecodeError(
            "length",
            "input length %d is not a multiple of 4" % len(characters),
        )

    if len(data_characters) % 4 == 1:
        raise DecodeError(
            "length",
            "%d data characters cannot encode a whole number of bytes"
            % len(data_characters),
        )

    required_padding = (-len(data_characters)) % 4
    if padding != required_padding:
        raise DecodeError(
            "padding",
            "expected %d '=' but found %d" % (required_padding, padding),
        )

    cleaned = "".join(char for char, _index in characters)
    try:
        return base64.b64decode(cleaned, validate=True)
    except binascii.Error as exc:  # pragma: no cover - guarded by checks above
        raise DecodeError("alphabet", str(exc)) from None
