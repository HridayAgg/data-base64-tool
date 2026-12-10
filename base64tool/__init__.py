"""A base64 encode/decode CLI with 76-column line wrapping."""

from .core import WRAP_COLUMNS, DecodeError, decode, encode

__all__ = ["WRAP_COLUMNS", "DecodeError", "decode", "encode"]
__version__ = "0.1.0"
