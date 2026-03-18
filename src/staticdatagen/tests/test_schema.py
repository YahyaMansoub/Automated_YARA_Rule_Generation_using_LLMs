import pytest

from ..static_analysis import schema


def test_build_empty_result_keys():
    result = schema.build_empty_result("abc123", "/path/to/file")
    
    expected_keys = {
        "sha256",
        "path",
        "size",
        "format",
        "arch",
        "entrypoint",
        "sections",
        "imports",
        "exports",
        "strings",
        "packers",
        "pe_fields",
        "capa",
        "intelligence",
        "yara_rules",
        "tags",
        "reporter",
        "first_seen",
        "last_seen",
        "signature",
        "imphash",
        "compile_timestamp",
        "subsystem",
        "is_dll",
        "sources",
    }
    
    assert set(result.keys()) == expected_keys


def test_build_empty_result_sources_flags():
    result = schema.build_empty_result("abc123")
    
    assert result["sources"]["malwarebazaar_found"] is False
    assert result["sources"]["local_static_completed"] is False
    assert result["sources"]["capa_completed"] is False


def test_merge_sources_prefers_local():
    local_result = {
        "sha256": "abc123",
        "path": "/local/path",
        "size": 1024,
        "format": "PE",
        "sections": [{"name": ".text"}],
        "imports": ["kernel32.dll"],
        "capa": {"capabilities": ["api_call"]},
    }
    
    mb_result = {
        "sha256": "abc123",
        "path": "/different/path",
        "size": 2048,
        "format": "ELF",
        "sections": [{"name": ".init"}],
        "imports": ["libc.so"],
        "yara_rules": ["rule1"],
        "tags": ["trojan"],
    }
    
    merged = schema.merge_sources(local_result, mb_result)
    
    assert merged["path"] == "/local/path"
    assert merged["size"] == 1024
    assert merged["format"] == "PE"
    assert merged["sections"] == [{"name": ".text"}]
    assert merged["imports"] == ["kernel32.dll"]


def test_merge_sources_keeps_mb_intelligence():
    local_result = {
        "sha256": "abc123",
        "path": "/path",
        "size": 1024,
    }
    
    mb_result = {
        "sha256": "abc123",
        "yara_rules": ["rule1"],
        "tags": ["trojan"],
        "reporter": "user123",
        "intelligence": {"downloads": 42},
    }
    
    merged = schema.merge_sources(local_result, mb_result)
    
    assert merged["yara_rules"] == ["rule1"]
    assert merged["tags"] == ["trojan"]
    assert merged["reporter"] == "user123"
    assert merged["intelligence"] == {"downloads": 42}
    assert merged["sources"]["malwarebazaar_found"] is True


def test_merge_sources_no_mb_result():
    local_result = {
        "sha256": "abc123",
        "path": "/path",
        "size": 1024,
    }
    
    merged = schema.merge_sources(local_result, None)
    
    assert merged["sources"]["malwarebazaar_found"] is False
    assert merged["sources"]["local_static_completed"] is True


def test_merge_sources_capa_completed_flag():
    local_result = {
        "sha256": "abc123",
        "path": "/path",
        "size": 1024,
        "capa": {"capabilities": ["api_call"]},
    }
    
    merged = schema.merge_sources(local_result, None)
    
    assert merged["sources"]["capa_completed"] is True


def test_merge_sources_stable_keys():
    local_result = schema.build_empty_result("abc123")
    merged = schema.merge_sources(local_result, None)
    
    expected_keys = {
        "sha256",
        "path",
        "size",
        "format",
        "arch",
        "entrypoint",
        "sections",
        "imports",
        "exports",
        "strings",
        "packers",
        "pe_fields",
        "capa",
        "intelligence",
        "yara_rules",
        "tags",
        "reporter",
        "first_seen",
        "last_seen",
        "signature",
        "imphash",
        "compile_timestamp",
        "subsystem",
        "is_dll",
        "sources",
    }
    
    assert set(merged.keys()) == expected_keys
