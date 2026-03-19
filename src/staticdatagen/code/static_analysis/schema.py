from typing import Any


def build_empty_result(
    sha256: str, path: str | None = None
) -> dict[str, Any]:
    """
    Build an empty result dictionary structure.

    Args:
        sha256: SHA256 hash of the sample.
        path: Optional file path.

    Returns:
        Empty result dictionary with all expected keys.
    """
    return {
        "sha256": sha256,
        "path": path,
        "size": None,
        "format": None,
        "arch": None,
        "entrypoint": None,
        "sections": [],
        "imports": [],
        "exports": [],
        "strings": [],
        "packers": [],
        "pe_fields": {},
        "capa": {},
        "intelligence": {},
        "yara_rules": [],
        "tags": [],
        "reporter": None,
        "first_seen": None,
        "last_seen": None,
        "signature": None,
        "imphash": None,
        "compile_timestamp": None,
        "subsystem": None,
        "is_dll": None,
        "sources": {
            "malwarebazaar_found": False,
            "local_static_completed": False,
            "capa_completed": False,
        },
    }


def merge_sources(
    local_result: dict[str, Any], mb_result: dict[str, Any] | None
) -> dict[str, Any]:
    """
    Merge local analysis and MalwareBazaar results.

    Prefers local file facts (path, size, sections, imports, exports, strings).
    Includes MalwareBazaar intelligence fields when available.

    Args:
        local_result: Result from local static analysis.
        mb_result: Result from MalwareBazaar lookup, or None.

    Returns:
        Merged result dictionary.
    """
    sha256 = local_result.get("sha256")
    merged = build_empty_result(sha256, local_result.get("path"))

    merged.update(local_result)

    if local_result.get("capa") and local_result["capa"].get("capabilities"):
        merged["sources"]["capa_completed"] = True

    if mb_result and not mb_result.get("error"):
        merged["sources"]["malwarebazaar_found"] = True

        for key in ["intelligence", "yara_rules", "tags", "reporter"]:
            if key in mb_result and mb_result[key]:
                merged[key] = mb_result[key]

        for key in ["first_seen", "last_seen", "signature"]:
            if key in mb_result and mb_result[key]:
                merged[key] = mb_result[key]

        if "imphash" in mb_result and mb_result["imphash"]:
            merged["imphash"] = mb_result["imphash"]

        if "compile_timestamp" in mb_result:
            merged["compile_timestamp"] = mb_result["compile_timestamp"]

        if "subsystem" in mb_result:
            merged["subsystem"] = mb_result["subsystem"]

        if "is_dll" in mb_result:
            merged["is_dll"] = mb_result["is_dll"]

    merged["sources"]["local_static_completed"] = True

    return merged
