import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from .schemas import SampleMetadata
from .config import DATASET_ROOT, REPORT_SEARCH_PATTERNS


def find_reports(root_dir: Path = DATASET_ROOT) -> List[Path]:
    """Recursively find all CAPE report JSON files."""
    reports = []
    for pattern in REPORT_SEARCH_PATTERNS:
        reports.extend(root_dir.rglob(pattern))
    return sorted(list(set(reports)))


def load_report(report_path: Path) -> Dict[str, Any]:
    """Load a single CAPE report JSON file."""
    try:
        with open(report_path, "r", encoding="utf-8", errors="ignore") as f:
            return json.load(f)
    except Exception as e:
        raise RuntimeError(f"Failed to load report {report_path}: {e}")


def extract_metadata(report_path: Path, report_data: Dict[str, Any]) -> SampleMetadata:
    """Extract metadata from a report, robust to missing keys."""
    # Try to get sample SHA256
    sample_sha256 = None
    if "info" in report_data and isinstance(report_data["info"], dict):
        sample_sha256 = report_data["info"].get("sha256")
    
    # Try to get sample ID
    sample_id = None
    if "info" in report_data and isinstance(report_data["info"], dict):
        sample_id = report_data["info"].get("id")
    
    # Try to get family label
    family_label = None
    if "info" in report_data and isinstance(report_data["info"], dict):
        family_label = report_data["info"].get("family")
    
    # Try to get timestamp
    timestamp = None
    if "info" in report_data and isinstance(report_data["info"], dict):
        timestamp = report_data["info"].get("timestamp")
    
    return SampleMetadata(
        report_path=str(report_path),
        sample_sha256=sample_sha256,
        sample_id=sample_id,
        family_label=family_label,
        timestamp=timestamp,
    )


def get_report_sample(report_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Safe extraction of dynamic analysis section."""
    if "behavior" in report_data:
        return report_data["behavior"]
    return None


def get_static_analysis(report_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Safe extraction of static analysis section."""
    if "static" in report_data:
        return report_data["static"]
    return None
