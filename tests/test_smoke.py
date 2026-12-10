"""Smoke tests: these must stay green from the first commit."""

from data_base64_tool import __version__, greet
from data_base64_tool.cli import main

def test_greet_named_user():
    assert greet("factory") == "hello, factory"

def test_greet_default():
    assert greet() == "hello, world"

def test_version_is_a_string():
    assert isinstance(__version__, str)
    assert __version__

def test_cli_prints_and_exits_zero(capsys):
    assert main(["ci"]) == 0
    assert "hello, ci" in capsys.readouterr().out
