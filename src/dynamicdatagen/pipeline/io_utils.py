import json
from pathlib import Path
from typing import Any, Dict, List
from datetime import datetime
from .schemas import GeneratedYARA, EvaluationMetrics


def save_generated_yara(yara: GeneratedYARA, output_dir: Path) -> Path:
    """Save a generated YARA rule to a file."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    family = yara.predicted_family.replace(" ", "_").replace("/", "_")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{family}_{timestamp}.yar"
    filepath = output_dir / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(yara.rule_text)
    
    # Save metadata as JSON
    metadata = {
        "rule_file": str(filepath),
        "predicted_family": yara.predicted_family,
        "sample_sha256": yara.sample_sha256,
        "source_report": yara.source_report,
        "generation_timestamp": yara.generation_timestamp,
        "is_valid": yara.is_valid,
        "validation_error": yara.validation_error,
        "rule_complexity": yara.rule_complexity,
    }
    metadata_path = output_dir / f"{family}_{timestamp}.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    
    return filepath


def save_evaluation_metrics(metrics: EvaluationMetrics, output_dir: Path) -> Path:
    """Save evaluation metrics to a JSON file."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"evaluation_metrics_{timestamp}.json"
    filepath = output_dir / filename
    
    data = {
        "total_rules": metrics.total_rules,
        "valid_syntax": metrics.valid_syntax,
        "syntax_validity_rate": metrics.syntax_validity_rate,
        "avg_rule_complexity": metrics.avg_rule_complexity,
        "rules_with_urls": metrics.rules_with_urls,
        "rules_with_domains": metrics.rules_with_domains,
        "rules_with_mutexes": metrics.rules_with_mutexes,
        "rules_with_registry": metrics.rules_with_registry,
        "timestamp": metrics.timestamp,
    }
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    
    return filepath


def save_intermediate_report(data: Dict[str, Any], name: str, output_dir: Path) -> Path:
    """Save intermediate processing results."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{name}_{timestamp}.json"
    filepath = output_dir / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)
    
    return filepath


def load_json_file(filepath: Path) -> Any:
    """Load a JSON file robustly."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        raise RuntimeError(f"Failed to load JSON from {filepath}: {e}")
