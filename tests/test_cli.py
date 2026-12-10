"""Tests for the command-line entry point."""

import runpy
import sys
import warnings

import pytest

from data_base64_tool import __version__
from data_base64_tool.cli import build_parser, main


def test_parser_defaults_to_world():
    assert build_parser().parse_args([]).name == "world"


def test_parser_accepts_positional_name():
    assert build_parser().parse_args(["factory"]).name == "factory"


def test_parser_uses_package_name_as_prog():
    assert build_parser().prog == "data_base64_tool"


def test_main_with_no_arguments_prints_default_greeting(capsys):
    assert main([]) == 0
    assert capsys.readouterr().out == "hello, world\n"


def test_main_reads_sys_argv_when_argv_is_none(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["data_base64_tool", "argv-user"])
    assert main(None) == 0
    assert capsys.readouterr().out == "hello, argv-user\n"


def test_version_flag_prints_version_and_exits_zero(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])
    assert excinfo.value.code == 0
    assert capsys.readouterr().out == "{0}\n".format(__version__)


def test_unknown_option_exits_two_and_reports_it(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--nope"])
    assert excinfo.value.code == 2
    assert "--nope" in capsys.readouterr().err


def test_running_as_a_module_invokes_main(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["data_base64_tool", "module"])
    # runpy warns because the module is already imported by this test file.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        with pytest.raises(SystemExit) as excinfo:
            runpy.run_module("data_base64_tool.cli", run_name="__main__")
    assert excinfo.value.code == 0
    assert capsys.readouterr().out == "hello, module\n"
