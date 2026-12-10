"""End-to-end tests for the command line interface."""

import base64
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args, input_bytes=b""):
    return subprocess.run(
        [sys.executable, "-m", "base64tool", *args],
        input=input_bytes,
        capture_output=True,
        cwd=str(REPO_ROOT),
    )


@pytest.mark.parametrize("data", [b"", b"hello world", bytes(range(256))], ids=repr)
def test_encode_stdin_then_decode_stdin_round_trips(data):
    encoded = run_cli("encode", input_bytes=data)
    assert encoded.returncode == 0
    assert encoded.stderr == b""

    decoded = run_cli("decode", input_bytes=encoded.stdout)
    assert decoded.returncode == 0
    assert decoded.stdout == data


def test_encode_wraps_stdin_output():
    result = run_cli("encode", input_bytes=bytes(range(256)))
    lines = result.stdout.splitlines()
    assert all(len(line) <= 76 for line in lines)
    assert result.stdout.endswith(b"\n")


def test_encode_wrap_zero_flag():
    result = run_cli("encode", "--wrap", "0", input_bytes=b"hello world")
    assert result.returncode == 0
    assert result.stdout == base64.b64encode(b"hello world") + b"\n"


def test_encode_reads_file(tmp_path):
    source = tmp_path / "input.bin"
    source.write_bytes(bytes(range(256)))
    result = run_cli("encode", str(source))
    assert result.returncode == 0
    assert "".join(result.stdout.decode("ascii").splitlines()) == base64.b64encode(
        bytes(range(256))
    ).decode("ascii")


def test_decode_reads_file(tmp_path):
    source = tmp_path / "input.b64"
    source.write_bytes(base64.encodebytes(bytes(range(256))))
    result = run_cli("decode", str(source))
    assert result.returncode == 0
    assert result.stdout == bytes(range(256))


@pytest.mark.parametrize(
    ("payload", "kind"),
    [
        (b"!!!!", "alphabet"),
        (b"A===", "padding"),
        (b"abc", "length"),
    ],
)
def test_decode_invalid_input_exits_non_zero_naming_class(payload, kind):
    result = run_cli("decode", input_bytes=payload)
    assert result.returncode != 0
    assert result.stdout == b""
    assert kind.encode("ascii") in result.stderr


def test_missing_file_exits_one(tmp_path):
    missing = tmp_path / "does-not-exist"
    result = run_cli("encode", str(missing))
    assert result.returncode == 1
    assert result.stdout == b""
    assert b"does-not-exist" in result.stderr


def test_dash_reads_stdin():
    result = run_cli("encode", "-", input_bytes=b"hello")
    assert result.returncode == 0
    assert result.stdout == base64.b64encode(b"hello") + b"\n"


def test_no_command_is_a_usage_error():
    result = run_cli()
    assert result.returncode == 2
    assert b"usage" in result.stderr
