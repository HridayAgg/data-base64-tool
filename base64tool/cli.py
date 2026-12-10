"""Command line interface for the base64 tool."""

from __future__ import annotations

import argparse
import sys

from .core import WRAP_COLUMNS, DecodeError, decode, encode


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="base64tool",
        description="Base64-encode or decode files and stdin, wrapping at 76 columns.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    encode_parser = subparsers.add_parser(
        "encode", help="base64-encode input (stdin by default)"
    )
    encode_parser.add_argument(
        "file", nargs="?", help="file to read; omit or use '-' for stdin"
    )
    encode_parser.add_argument(
        "-w",
        "--wrap",
        type=int,
        default=WRAP_COLUMNS,
        metavar="COLUMNS",
        help="wrap encoded output at COLUMNS (default 76; 0 disables wrapping)",
    )

    decode_parser = subparsers.add_parser(
        "decode", help="base64-decode input (stdin by default)"
    )
    decode_parser.add_argument(
        "file", nargs="?", help="file to read; omit or use '-' for stdin"
    )
    return parser


def _read_input(path):
    if path is None or path == "-":
        return sys.stdin.buffer.read()
    with open(path, "rb") as handle:
        return handle.read()


def main(argv=None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        raw = _read_input(args.file)
    except OSError as exc:
        print("base64tool: %s" % exc, file=sys.stderr)
        return 1

    if args.command == "encode":
        sys.stdout.write(encode(raw, wrap=args.wrap))
        sys.stdout.flush()
        return 0

    try:
        data = decode(raw)
    except DecodeError as exc:
        print("base64tool: %s" % exc, file=sys.stderr)
        return 2

    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()
    return 0
