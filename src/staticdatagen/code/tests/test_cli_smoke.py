import sys

import pytest

from ..static_analysis.cli import main


def test_cli_help(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["cli", "--help"])
    
    with pytest.raises(SystemExit) as exc_info:
        main()
    
    assert exc_info.value.code == 0


def test_cli_missing_file(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["cli", "/nonexistent/file.bin"])
    
    result = main()
    assert result == 1


def test_cli_no_sample_arg(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["cli"])
    
    with pytest.raises(SystemExit):
        main()
