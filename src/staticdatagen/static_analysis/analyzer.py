import hashlib
import json
import math
import re
import struct
import subprocess
from pathlib import Path
from typing import Any

from . import malwarebazaar, schema

try:
    import lief
except ImportError:
    lief = None

try:
    import pefile
except ImportError:
    pefile = None


def shannon_entropy(data: bytes) -> float:
    """Calculate Shannon entropy of binary data."""
    if not data:
        return 0.0
    freq = {}
    for byte in data:
        freq[byte] = freq.get(byte, 0) + 1
    entropy = 0.0
    for count in freq.values():
        p = count / len(data)
        entropy -= p * math.log2(p)
    return entropy


def _get_strings(data: bytes, min_len: int = 4, max_count: int = 1000) -> list[str]:
    """Extract ASCII strings from binary data."""
    strings = []
    current = b""
    for byte in data:
        if 32 <= byte <= 126:
            current += bytes([byte])
        else:
            if len(current) >= min_len:
                try:
                    strings.append(current.decode("ascii"))
                except (UnicodeDecodeError, AttributeError):
                    pass
            current = b""
    if len(current) >= min_len:
        try:
            strings.append(current.decode("ascii"))
        except (UnicodeDecodeError, AttributeError):
            pass
    return list(dict.fromkeys(strings))[:max_count]


def _detect_packers(strings: list[str], sections: list[dict]) -> list[str]:
    """Detect packer hints from strings and section names."""
    packers = []
    packer_strings = {"UPX", "themida", "vmprotect", "aspack", "petite", "kkrunchy"}
    section_names = {s.lower() for s in [sec.get("name", "") for sec in sections]}

    for packer in packer_strings:
        if any(packer.lower() in s.lower() for s in strings):
            packers.append(packer)
        if packer.lower() in section_names:
            packers.append(packer)

    packed_sections = {"upt", "cc", ".reloc", ".rsrc"}
    if any(s in section_names for s in packed_sections):
        packers.append("possible_packed")

    return list(dict.fromkeys(packers))


def _get_pe_fields(binary_path: Path) -> dict[str, Any]:
    """Extract PE-specific fields using pefile."""
    if not pefile:
        return {}

    try:
        pe = pefile.PE(str(binary_path), fast_load=True)
        result = {}

        if hasattr(pe, "OPTIONAL_HEADER"):
            result["imphash"] = pe.imphash
            result["compile_timestamp"] = pe.FILE_HEADER.TimeDateStamp
            result["subsystem"] = pe.OPTIONAL_HEADER.Subsystem
            result["is_dll"] = bool(pe.OPTIONAL_HEADER.DllCharacteristics & 0x2000)

        return result
    except Exception:
        return {}


def _run_capa(path: Path) -> dict[str, Any]:
    """Run capa analysis on binary."""
    capa_cmd = None
    for cmd in ["capa.exe", "capa"]:
        try:
            subprocess.run(
                [cmd, "--version"],
                capture_output=True,
                timeout=5,
            )
            capa_cmd = cmd
            break
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

    if not capa_cmd:
        return {"error": "capa not found"}

    try:
        result = subprocess.run(
            [capa_cmd, "-j", str(path)],
            capture_output=True,
            timeout=60,
            text=True,
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            return {
                "capabilities": [
                    c.get("name", "") for c in data.get("rules", []) if c.get("matched")
                ],
                "attack": list(
                    {
                        a
                        for rule in data.get("rules", [])
                        if rule.get("matched")
                        for a in rule.get("meta", {}).get("attack", [])
                    }
                ),
                "mbc": list(
                    {
                        m
                        for rule in data.get("rules", [])
                        if rule.get("matched")
                        for m in rule.get("meta", {}).get("mbc", [])
                    }
                ),
            }
    except (subprocess.TimeoutExpired, json.JSONDecodeError, Exception):
        pass

    return {"error": "capa analysis failed"}


def analyze_local_sample(path: str | Path) -> dict[str, Any]:
    """
    Analyze a local malware sample with static analysis.

    Args:
        path: Path to the sample file.

    Returns:
        Dictionary with analysis results.
    """
    path = Path(path)
    if not path.exists():
        return {"error": "file not found"}

    result = {
        "sha256": None,
        "path": str(path.resolve()),
        "size": path.stat().st_size,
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
    }

    try:
        with open(path, "rb") as f:
            binary_data = f.read()
        result["sha256"] = hashlib.sha256(binary_data).hexdigest()
    except Exception:
        return result

    if not lief:
        return result

    try:
        binary = lief.parse(str(path))
    except Exception:
        return result

    if not binary:
        return result

    try:
        result["format"] = str(binary.format).replace("Binary.Format.", "")
    except Exception:
        pass

    try:
        result["arch"] = str(binary.header.machine_type).replace("ARCH.", "")
    except Exception:
        pass

    try:
        result["entrypoint"] = binary.entrypoint
    except Exception:
        pass

    try:
        for section in binary.sections:
            sec_dict = {
                "name": section.name,
                "size": section.size,
                "virtual_size": section.virtual_size,
                "entropy": shannon_entropy(section.content),
                "flags": str(section.flags),
            }
            result["sections"].append(sec_dict)
    except Exception:
        pass

    try:
        imports = set()
        if hasattr(binary, "imported_functions"):
            for func in binary.imported_functions:
                if func.name:
                    imports.add(func.name)
        result["imports"] = sorted(list(imports))
    except Exception:
        pass

    try:
        exports = set()
        if hasattr(binary, "exported_functions"):
            for func in binary.exported_functions:
                if func.name:
                    exports.add(func.name)
        result["exports"] = sorted(list(exports))
    except Exception:
        pass

    try:
        result["strings"] = _get_strings(binary_data)
    except Exception:
        pass

    try:
        result["packers"] = _detect_packers(result["strings"], result["sections"])
    except Exception:
        pass

    try:
        result["pe_fields"] = _get_pe_fields(path)
    except Exception:
        pass

    try:
        result["capa"] = _run_capa(path)
    except Exception:
        result["capa"] = {"error": "capa execution failed"}

    return result


def analyze_sample(
    path: str | Path, malwarebazaar_first: bool = True
) -> dict[str, Any]:
    """
    Analyze a malware sample: query MalwareBazaar then local static analysis.

    Args:
        path: Path to the sample file.
        malwarebazaar_first: Query MalwareBazaar before local analysis.

    Returns:
        Merged result dictionary from both sources.
    """
    path = Path(path)

    if not path.exists():
        return {"error": "file not found"}

    try:
        with open(path, "rb") as f:
            sha256 = hashlib.sha256(f.read()).hexdigest()
    except Exception:
        return {"error": "cannot read file"}

    mb_result = None
    if malwarebazaar_first:
        mb_result = malwarebazaar.lookup_hash(sha256)

    local_result = analyze_local_sample(path)

    if "error" in local_result:
        return local_result

    merged = schema.merge_sources(local_result, mb_result)

    return merged
