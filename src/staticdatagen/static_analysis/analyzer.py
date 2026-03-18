from pathlib import Path
from typing import Any


def analyze_sample(path: str | Path, malwarebazaar_first: bool = True) -> dict[str, Any]:
    """
    Analyze a malware sample with static analysis.
    
    Args:
        path: Path to the sample file.
        malwarebazaar_first: Query MalwareBazaar before local analysis.
        
    Returns:
        Dictionary with analysis results.
    """
    pass
